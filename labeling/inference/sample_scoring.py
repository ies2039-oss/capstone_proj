"""Draw a simple random sample without replacement from the kept records."""
import argparse
import hashlib
import json
import random
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def digest(path):
    sha = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            sha.update(chunk)
    return sha.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path,
                        default=Path('dataset/labeling/FINAL/kept.parquet'))
    parser.add_argument('--output', type=Path,
                        default=Path('dataset/scoring/pilot-v1'))
    parser.add_argument('--size', type=int, default=100)
    parser.add_argument('--seed', type=int, default=20261205)
    args = parser.parse_args()
    source = pq.ParquetFile(args.source)
    total = source.metadata.num_rows
    if not 1 <= args.size <= total:
        parser.error('Sample size must be between 1 and the source row count')
    indices = random.Random(args.seed).sample(range(total), args.size)
    wanted, found, offset = set(indices), {}, 0
    for group in range(source.num_row_groups):
        count = source.metadata.row_group(group).num_rows
        selected = sorted(i for i in wanted if offset <= i < offset + count)
        if selected:
            table = source.read_row_group(group)
            rows = table.take(pa.array([i - offset for i in selected])).to_pylist()
            found.update(zip(selected, rows))
        offset += count
    rows = [found[i] for i in indices]
    ids = [r['record_id'] for r in rows]
    if len(set(ids)) != args.size or any(r['final_decision'] != 'keep' for r in rows):
        raise ValueError('Selected rows must be unique kept records')
    args.output.mkdir(parents=True, exist_ok=False)
    pq.write_table(pa.Table.from_pylist(rows, schema=source.schema_arrow),
                   args.output / 'sample.parquet', compression='zstd')
    inputs = args.output / 'llm_inputs.jsonl'
    with inputs.open('w', encoding='utf-8') as stream:
        for row in rows:
            record = dict(record_id=row['record_id'], record_type=row['record_type'],
                target_text=row['original_text'] or '',
                post_context_title=row['parent_post_title'] or '',
                post_context_body=row['parent_post_body'] or '')
            stream.write(json.dumps(record, ensure_ascii=False) + '\n')
    manifest = dict(source=str(args.source), source_sha256=digest(args.source),
        population_rows=total, sample_size=args.size, seed=args.seed,
        method='random.Random(seed).sample(range(population_rows), sample_size)',
        replacement=False, stratification=None, exclusions=None,
        inclusion_probability=args.size / total, source_row_indices=indices,
        record_ids=ids, input_sha256=digest(inputs),
        sampler_sha256=digest(Path(__file__)))
    (args.output / 'sampling_manifest.json').write_text(
        json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(f'Saved {args.size} randomly selected records from {total} to {args.output}')


if __name__ == '__main__':
    main()
