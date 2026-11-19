"""Label one corpus shard with batched Transformers; resume saved successes."""
import argparse
import fcntl
import gc
import hashlib
import importlib.metadata
import json
import os
import time
from pathlib import Path

import pyarrow.parquet as pq
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
from benchmark_qwen import validate
from run_qwen import digest


def load_done(path):
    # Only an interrupted final write may be discarded; earlier damage is an error.
    done = set()
    if not path.exists():
        return done
    with path.open('r+b') as stream:
        while True:
            start = stream.tell()
            line = stream.readline()
            if not line:
                break
            try:
                result = json.loads(line)
            except json.JSONDecodeError:
                if stream.read(1):
                    raise ValueError('Damaged predictions before final line')
                stream.truncate(start)
                break
            rid = result['record_id']
            if rid in done:
                raise ValueError(f'Duplicate saved prediction: {rid}')
            done.add(rid)
            if not line.endswith(b'\n'):
                stream.seek(0, 2)
                stream.write(b'\n')
                break
    return done


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--shards', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--shard', type=int, required=True)
    parser.add_argument('--batch-size', type=int, default=8)
    args = parser.parse_args()
    if args.batch_size < 1 or not 0 <= args.shard < 64:
        parser.error('Use positive batch size and shard 0–63')
    if not torch.cuda.is_available():
        raise RuntimeError('Run inside a Slurm GPU allocation')
    inventory = args.shards / 'manifest.json'
    manifest = json.loads(inventory.read_text())
    if manifest['status'] != 'complete':
        raise ValueError('Sharding is incomplete')
    part = manifest['parts'][args.shard]
    source = args.shards / part['file']
    if digest(source) != part['sha256']:
        raise ValueError('Shard checksum mismatch')
    folder = args.output / f'shard-{args.shard:02d}'
    folder.mkdir(parents=True, exist_ok=True)
    lock = (folder / '.lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    here = Path(__file__).resolve().parent
    prompt = here.parent / 'llm_prompt.md'
    settings = dict(do_sample=True, temperature=0.7, top_p=0.8, top_k=20,
                    max_new_tokens=256)
    provenance = dict(shard=part, inventory_sha256=digest(inventory),
        model=str(args.model.resolve()), batch_size=args.batch_size,
        settings=settings, enable_thinking=False, seed=20261107,
        seed_scope='hash of ordered batch IDs; regrouping on resume can change samples',
        prompt_sha256=digest(prompt), runner_sha256=digest(Path(__file__)),
        validator_sha256=digest(here / 'benchmark_qwen.py'),
        digest_helper_sha256=digest(here / 'run_qwen.py'),
        model_metadata={p.name: digest(p) for p in args.model.iterdir()
            if p.name in {'config.json', 'tokenizer_config.json',
                          'model.safetensors.index.json', 'generation_config.json'}},
        packages={p: importlib.metadata.version(p) for p in
                  ['torch', 'transformers', 'accelerate', 'pyarrow']})
    run_manifest = folder / 'run_manifest.json'
    if run_manifest.exists():
        if json.loads(run_manifest.read_text()) != provenance:
            raise ValueError('Configuration changed; use a new output root')
    else:
        if any(p.name != '.lock' for p in folder.iterdir()):
            raise ValueError('Output files exist without a run manifest')
        run_manifest.write_text(json.dumps(provenance, indent=2)+'\n')
        (folder / 'prompt.md').write_text(prompt.read_text())
    predictions = folder / 'predictions.jsonl'
    done = load_done(predictions)
    all_ids = pq.read_table(source, columns=['record_id']).column(0).to_pylist()
    if len(all_ids) != part['rows'] or len(set(all_ids)) != len(all_ids):
        raise ValueError('Unexpected shard count or duplicate IDs')
    if not done <= set(all_ids):
        raise ValueError('Saved predictions contain IDs outside this shard')
    if len(done) == len(all_ids):
        print(f'Shard {args.shard}: all {len(done)} records already complete', flush=True)
        return
    total_started = time.monotonic()
    tokenizer = AutoTokenizer.from_pretrained(args.model, local_files_only=True,
                                              padding_side='left')
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(args.model, local_files_only=True,
        torch_dtype=torch.bfloat16, device_map={'': 0})
    model.eval()
    limit = min(32768, model.config.max_position_embeddings)
    system = prompt.read_text()
    torch.cuda.reset_peak_memory_stats()
    started = time.monotonic()
    succeeded = failed = oom_splits = 0
    with predictions.open('a', buffering=1) as output, \
         (folder / 'errors.jsonl').open('a', buffering=1) as errors:
        def error(record, message, raw=None):
            nonlocal failed
            errors.write(json.dumps(dict(record_id=record['record_id'],
                error=message, raw_response=raw), ensure_ascii=False)+'\n')
            failed += 1

        def generate(items):
            inputs = tokenizer([x[1] for x in items], padding=True,
                               return_tensors='pt').to('cuda')
            seed_text = '|'.join(x[0]['record_id'] for x in items)
            seed = int(hashlib.sha256(seed_text.encode()).hexdigest()[:8], 16)
            set_seed((20261107 + seed) % 2**32)
            with torch.inference_mode():
                tokens = model.generate(**inputs, **settings,
                                        pad_token_id=tokenizer.pad_token_id)
            return tokenizer.batch_decode(tokens[:, inputs.input_ids.shape[1]:],
                                          skip_special_tokens=True)

        def process(items):
            nonlocal succeeded, oom_splits
            oom = False
            try:
                responses = generate(items)
            except torch.cuda.OutOfMemoryError:
                oom = True
            # Retry outside the exception scope so failed tensors can be released.
            if oom:
                gc.collect()
                torch.cuda.empty_cache()
                if len(items) == 1:
                    error(items[0][0], 'GPU out of memory at batch size 1')
                else:
                    oom_splits += 1
                    mid = len(items) // 2
                    process(items[:mid])
                    process(items[mid:])
                return
            for (record, _, length), raw in zip(items, responses):
                try:
                    result = validate(raw.strip(), record['record_id'])
                except (ValueError, TypeError, KeyError) as exc:
                    error(record, str(exc), raw)
                    continue
                result['input_tokens'] = length
                output.write(json.dumps(result, ensure_ascii=False)+'\n')
                succeeded += 1
            output.flush()
            os.fsync(output.fileno())

        pending = []
        for chunk in pq.ParquetFile(source).iter_batches(batch_size=1024):
            for row in chunk.to_pylist():
                if row['record_id'] in done:
                    continue
                record = dict(record_id=row['record_id'], record_type=row['record_type'],
                    target_text=row['original_text'],
                    post_context_title=row['parent_post_title'],
                    post_context_body=row['parent_post_body'])
                text = tokenizer.apply_chat_template([
                    dict(role='system', content=system),
                    dict(role='user', content=json.dumps(record, ensure_ascii=False))],
                    tokenize=False, add_generation_prompt=True, enable_thinking=False)
                length = len(tokenizer(text).input_ids)
                if length + settings['max_new_tokens'] > limit:
                    error(record, f'Input exceeds context limit: {length}; no truncation')
                    continue
                pending.append((record, text, length))
                if len(pending) == args.batch_size:
                    process(pending)
                    pending = []
                    print(f'Shard {args.shard}: {len(done)+succeeded}/{part["rows"]} saved; '
                          f'{failed} errors this attempt', flush=True)
            if pending:
                process(pending)
                pending = []
        errors.flush()
        os.fsync(errors.fileno())
    elapsed = time.monotonic() - started
    summary = dict(shard=args.shard, input_rows=part['rows'], resumed=len(done),
        succeeded_this_attempt=succeeded, failed_this_attempt=failed,
        successful_total=len(done)+succeeded,
        status='complete' if len(done)+succeeded == part['rows'] else 'incomplete',
        seconds_excluding_model_load=round(elapsed, 3),
        total_seconds=round(time.monotonic()-total_started, 3),
        records_per_second=round(succeeded/elapsed, 4), oom_splits=oom_splits,
        peak_reserved_gpu_gib=round(torch.cuda.max_memory_reserved()/2**30, 2),
        gpu=torch.cuda.get_device_name(0))
    temporary = folder / 'summary.tmp'
    temporary.write_text(json.dumps(summary, indent=2)+'\n')
    temporary.replace(folder / 'summary.json')
    print(json.dumps(summary), flush=True)
    if summary['status'] != 'complete':
        raise SystemExit('Shard incomplete; inspect errors.jsonl and resubmit to retry')


if __name__ == '__main__':
    main()
