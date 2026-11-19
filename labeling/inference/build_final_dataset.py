"""Join reviewed candidate decisions to prepared metadata and export CSV/Parquet."""
import argparse
import csv
import gzip
import json
from collections import Counter
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / 'dataset/labeling/corpus'
PREPARED = ROOT / 'dataset/prepared'
OUTPUT = ROOT / 'dataset/labeling/FINAL'


def integer(value):
    return None if value in ('', None) else int(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--predictions', type=Path, required=True,
                        help='Gzipped kept/uncertain JSONL exported from Torch')
    args = parser.parse_args()
    csv.field_size_limit(100_000_000)
    outputs = [OUTPUT / f'{name}.{ext}' for name in ['all_candidates', 'kept']
               for ext in ['csv', 'parquet']]
    if any(p.exists() for p in outputs):
        raise FileExistsError('Final exports already exist; do not overwrite silently')
    with (CORPUS / 'review/uncertain_reviewed.csv').open(encoding='utf-8-sig') as stream:
        reviewed = {r['record_id']: r for r in csv.DictReader(stream)}
    approved = {}
    with (CORPUS / 'review/unresolved_reviewed.csv').open(encoding='utf-8-sig') as stream:
        for row in csv.DictReader(stream):
            approved[row['record_id']] = row
    labels = {}
    with gzip.open(args.predictions, 'rt', encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            rid = row['record_id']
            if rid in labels:
                raise ValueError(f'Duplicate candidate ID: {rid}')
            original_decision = row['final_decision']
            label = {k: row[k] for k in ['record_id', 'final_decision', 'model_reason',
                'model_topic_label', 'model_us_label', 'model_political_label']}
            label['shard'] = int(row['shard'])
            label['decision_source'] = 'qwen'
            label['review_reason'] = ''
            if rid in approved:
                label['decision_source'] = 'assistant_review_user_approved'
                label['review_reason'] = approved[rid]['decision_reason']
            if original_decision == 'uncertain':
                review = reviewed[rid]
                label['final_decision'] = review['reviewed_final_decision']
                label['decision_source'] = review['decision_source']
                label['review_reason'] = review['review_reason']
            if label['final_decision'] not in {'keep', 'exclude'}:
                raise ValueError(f'Unresolved final decision: {rid}')
            label['model_name'] = 'Qwen/Qwen3-14B'
            label['prompt_version'] = 'v6' if label['shard'] < 4 else 'v6-no-id'
            labels[rid] = label
    if len(labels) != 600711 or not set(reviewed) <= labels.keys():
        raise ValueError('Candidate or review coverage differs from expected cohort')
    print(f'Loaded {len(labels):,} candidates and {len(reviewed)} reviewed decisions', flush=True)
    strings = ['record_id', 'final_decision', 'original_text', 'model_reason',
        'model_topic_label', 'model_us_label', 'model_political_label',
        'record_type', 'subreddit', 'post_join_id', 'parent_post_title',
        'parent_post_body', 'context_status', 'author', 'reddit_url',
        'decision_source', 'review_reason', 'model_name', 'prompt_version']
    columns = ['shard', 'record_id', 'final_decision', 'original_text', 'model_reason',
        'model_topic_label', 'model_us_label', 'model_political_label',
        'record_type', 'subreddit', 'created_at_utc', 'year_utc', 'post_join_id',
        'parent_post_title', 'parent_post_body', 'context_status', 'author',
        'score', 'num_comments', 'reddit_url', 'decision_source', 'review_reason',
        'model_name', 'prompt_version']
    types = {name: pa.large_string() for name in strings}
    types.update(shard=pa.int16(), created_at_utc=pa.timestamp('us', tz='UTC'),
                 year_utc=pa.int64(), score=pa.int64(), num_comments=pa.int64())
    schema = pa.schema([(name, types[name]) for name in columns])
    metadata = ['record_id', 'record_type', 'subreddit', 'created_at_utc', 'year_utc',
        'post_join_id', 'original_text', 'parent_post_title', 'parent_post_body',
        'context_status', 'author', 'score', 'reddit_url', 'num_comments']
    manifest = json.loads((PREPARED / 'preparation_manifest.json').read_text())
    if manifest['status'] != 'complete':
        raise ValueError('Prepared data are incomplete')
    OUTPUT.mkdir(parents=True, exist_ok=True)
    counts = Counter()
    with (OUTPUT / 'all_candidates.csv.tmp').open('w', encoding='utf-8-sig', newline='') as all_csv, \
         (OUTPUT / 'kept.csv.tmp').open('w', encoding='utf-8-sig', newline='') as kept_csv, \
         pq.ParquetWriter(OUTPUT / 'all_candidates.parquet.tmp', schema, compression='zstd') as all_pq, \
         pq.ParquetWriter(OUTPUT / 'kept.parquet.tmp', schema, compression='zstd') as kept_pq:
        all_writer = csv.DictWriter(all_csv, fieldnames=columns)
        kept_writer = csv.DictWriter(kept_csv, fieldnames=columns)
        all_writer.writeheader()
        kept_writer.writeheader()
        for kind in ['posts', 'comments']:
            for part in manifest['datasets'][kind]['parts']:
                source = pq.ParquetFile(PREPARED / part)
                available = [c for c in metadata if c in source.schema.names]
                for batch in source.iter_batches(batch_size=4096, columns=available):
                    indices = [i for i, rid in enumerate(batch.column(
                        batch.schema.get_field_index('record_id')).to_pylist()) if rid in labels]
                    if not indices:
                        continue
                    selected = batch.take(pa.array(indices, type=pa.int64()))
                    output_rows = []
                    for row in selected.to_pylist():
                        label = labels.pop(row['record_id'])
                        row['score'] = integer(row['score'])
                        row['num_comments'] = integer(row.get('num_comments'))
                        row.update(label)
                        row = {c: row[c] for c in columns}
                        output_rows.append(row)
                        counts[row['final_decision']] += 1
                        csv_row = dict(row, created_at_utc=row['created_at_utc'].isoformat())
                        all_writer.writerow(csv_row)
                        if row['final_decision'] == 'keep':
                            kept_writer.writerow(csv_row)
                    table = pa.Table.from_pylist(output_rows, schema=schema)
                    all_pq.write_table(table)
                    keep_rows = [r for r in output_rows if r['final_decision'] == 'keep']
                    if keep_rows:
                        kept_pq.write_table(pa.Table.from_pylist(keep_rows, schema=schema))
                print(f'Joined {part}; {sum(counts.values()):,} exported', flush=True)
    if labels or sum(counts.values()) != 600711:
        raise ValueError(f'Missing prepared records: {len(labels)}')
    for name in ['all_candidates', 'kept']:
        for ext in ['csv', 'parquet']:
            temporary = OUTPUT / f'{name}.{ext}.tmp'
            temporary.replace(OUTPUT / f'{name}.{ext}')
    print(json.dumps(dict(rows=dict(counts), total=sum(counts.values()),
        files={p.name: p.stat().st_size for p in outputs})), flush=True)


if __name__ == '__main__':
    main()
