"""Split prepared records into 64 balanced Parquet shards for corpus labeling."""
import argparse
import hashlib
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

FIELDS = ['record_id', 'record_type', 'original_text', 'parent_post_title',
          'parent_post_body']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', type=Path, default=Path('dataset/prepared'))
    parser.add_argument('--output', type=Path, default=Path('dataset/labeling/corpus/shards'))
    args = parser.parse_args()
    source = args.prepared / 'preparation_manifest.json'
    prepared = json.loads(source.read_text())
    if prepared['status'] != 'complete':
        raise ValueError('Preparation is incomplete')
    args.output.mkdir(parents=True, exist_ok=False)
    writers, counts, offset = {}, [0] * 64, 0
    try:
        for kind in ['posts', 'comments']:
            kind_rows = 0
            for part in prepared['datasets'][kind]['parts']:
                for batch in pq.ParquetFile(args.prepared / part).iter_batches(
                        batch_size=16384, columns=FIELDS):
                    table = pa.Table.from_batches([batch])
                    for shard in range(64):
                        indices = list(range((shard - offset) % 64, len(table), 64))
                        if not indices:
                            continue
                        selected = table.take(pa.array(indices, type=pa.int64()))
                        if shard not in writers:
                            writers[shard] = pq.ParquetWriter(
                                args.output / f'shard-{shard:02d}.parquet',
                                selected.schema, compression='snappy')
                        writers[shard].write_table(selected)
                        counts[shard] += len(selected)
                    offset += len(table)
                    kind_rows += len(table)
                print(f'Sharded {part}: {offset:,} total records', flush=True)
            if kind_rows != prepared['datasets'][kind]['rows']:
                raise ValueError(f'Prepared row count mismatch: {kind}')
    finally:
        for writer in writers.values():
            writer.close()
    parts = []
    for shard, count in enumerate(counts):
        path = args.output / f'shard-{shard:02d}.parquet'
        parts.append(dict(shard=shard, file=path.name, rows=count,
                          sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    manifest = dict(status='complete', total_rows=offset, num_shards=64,
        assignment='Global row index modulo 64; posts then comments in manifest order',
        prepared_manifest_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        parts=parts)
    (args.output / 'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(f'Saved {offset:,} records across 64 shards to {args.output}')


if __name__ == '__main__':
    main()
