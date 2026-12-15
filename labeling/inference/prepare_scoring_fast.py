"""Split original shards into five shorter tasks without changing record coverage."""
import json
from pathlib import Path
from sample_scoring import digest

original = Path('dataset/scoring/full-v1')
root = Path('dataset/scoring/full-v2')
root.mkdir(exist_ok=True)
(root / 'shards').mkdir(exist_ok=True)
manifest = json.loads((original / 'manifest.json').read_text())
parts = []
for shard in manifest['shards']:
    lines = Path(shard['path']).open().readlines()
    for part in range(5):
        index = shard['shard'] * 5 + part
        selected = lines[part*2000:(part+1)*2000] if part < 4 else lines[8000:]
        path = root / 'shards' / f'{index:03d}.jsonl'
        path.write_text(''.join(selected))
        parts.append(dict(shard=index, original_shard=shard['shard'],
            group=shard['group'], records=len(selected), path=str(path),
            sha256=digest(path)))
assert sum(p['records'] for p in parts) == manifest['remaining']
manifest['shards'] = parts
manifest['parent_manifest_sha256'] = digest(original / 'manifest.json')
(root / 'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
print(f'Prepared {len(parts)} smaller tasks, {sum(p["records"] for p in parts)} records')
