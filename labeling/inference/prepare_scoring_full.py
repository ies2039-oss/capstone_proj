"""Exclude completed IDs and prepare six independently downloadable groups."""
import csv
import json
from pathlib import Path
import pyarrow.parquet as pq
from sample_scoring import digest

root = Path('dataset/scoring/full-v1')
source = Path('dataset/labeling/FINAL/kept.parquet')
completed = Path('dataset/scoring/usage-pilot-1000/codex-run/labels.csv')
labels = list(csv.DictReader(completed.open(encoding='utf-8-sig')))
excluded = {r['record_id'] for r in labels}
if len(excluded) != len(labels):
    raise ValueError('Duplicate completed IDs')
root.mkdir(exist_ok=True)
(root / 'shards').mkdir(exist_ok=True)
if (root / 'manifest.json').exists():
    raise ValueError('Preparation already complete')
seen, matched, shards = set(), set(), []
stream, count = None, 0
try:
    for batch in pq.ParquetFile(source).iter_batches(batch_size=4096):
        for row in batch.to_pylist():
            rid = row['record_id']
            if rid in seen:
                raise ValueError(f'Duplicate source ID: {rid}')
            seen.add(rid)
            if rid in excluded:
                matched.add(rid)
                continue
            group = min(count // 100000, 5)
            # Ten ~10k shards per group; final shard absorbs the last 142 rows.
            shard = group * 10 + min((count - group * 100000) // 10000, 9)
            if not shards or shard != shards[-1]['shard']:
                if stream:
                    stream.close()
                path = root / 'shards' / f'{shard:03d}.jsonl'
                stream = path.open('x')
                shards.append(dict(shard=shard, group=group + 1, records=0,
                                   path=str(path)))
            payload = dict(record_id=rid, record_type=row['record_type'],
                target_text=row['original_text'] or '',
                post_context_title=row['parent_post_title'] or '',
                post_context_body=row['parent_post_body'] or '')
            stream.write(json.dumps(payload, ensure_ascii=False) + '\n')
            shards[-1]['records'] += 1
            count += 1
finally:
    if stream:
        stream.close()
if matched != excluded:
    raise ValueError('Some completed IDs are absent from source')
for item in shards:
    item['sha256'] = digest(Path(item['path']))
manifest = dict(source=str(source), source_sha256=digest(source),
    completed=str(completed), completed_sha256=digest(completed),
    population=len(seen), excluded=len(excluded), remaining=count,
    excluded_ids=sorted(excluded), shards=shards)
(root / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps(dict(population=len(seen), excluded=len(excluded),
                     remaining=count, shards=len(shards))))
