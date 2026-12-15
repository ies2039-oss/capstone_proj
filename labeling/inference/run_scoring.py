"""Score pilot JSONL on one GPU and export predictions plus a review CSV."""
import argparse
import csv
import gc
import importlib.metadata
import json
import time
from pathlib import Path

from sample_scoring import digest


FIELDS = ('policy_score', 'expression_score', 'target_groups',
          'policy_reason', 'expression_reason')
TARGETS = {'immigrant_foreign_workers', 'political_groups', 'employers_recruiters',
           'government_officials', 'other_people_groups', 'unclear'}
INPUTS = ('record_type', 'target_text', 'post_context_title', 'post_context_body')


def validate(raw):
    result = json.loads(raw)
    if not isinstance(result, dict) or set(result) != set(FIELDS):
        raise ValueError('Expected exactly the five scoring fields')
    for field in FIELDS[:2]:
        value = result[field]
        if value is not None and (type(value) is not int or not -3 <= value <= 3):
            raise ValueError(f'{field} must be an integer -3 to +3 or null')
    groups = result['target_groups']
    if (not isinstance(groups, list) or
            any(not isinstance(g, str) or g not in TARGETS for g in groups)):
        raise ValueError('Invalid target_groups')
    if len(set(groups)) != len(groups):
        raise ValueError('Duplicate target groups')
    score = result['expression_score']
    if (score in (None, 0) and groups) or (score not in (None, 0) and not groups):
        raise ValueError('Target groups must correspond to a nonzero Y score')
    for field in FIELDS[3:]:
        reason = result[field]
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f'Missing {field}')
        if len(reason.split()) > 25:
            raise ValueError(f'{field} exceeds 25 words')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--batch-size', type=int, default=8)
    parser.add_argument('--max-new-tokens', type=int, default=1024)
    args = parser.parse_args()
    if min(args.batch_size, args.max_new_tokens) < 1:
        parser.error('Batch size and token budget must be positive')
    records = [json.loads(s) for s in args.input.read_text().splitlines() if s.strip()]
    ids = [r['record_id'] for r in records]
    if not records or any(not isinstance(i, str) or not i for i in ids):
        raise ValueError('Input needs nonempty string record IDs')
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate input IDs')
    for record in records:
        if any(not isinstance(record.get(k), str) for k in INPUTS):
            raise ValueError(f'Missing text fields for {record["record_id"]}')
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    if not torch.cuda.is_available():
        raise RuntimeError('Run inside a Slurm GPU allocation')
    here = Path(__file__).resolve().parent
    prompt, guide = here / 'scoring_prompt.md', here.parent / 'scoring_codebook.md'
    system = prompt.read_text()
    args.output.mkdir(parents=True, exist_ok=False)
    settings = dict(do_sample=False, max_new_tokens=args.max_new_tokens)
    manifest = dict(model=str(args.model.resolve()), records=len(records),
        batch_size=args.batch_size, enable_thinking=False, settings=settings,
        input_sha256=digest(args.input), prompt_sha256=digest(prompt),
        codebook_sha256=digest(guide), runner_sha256=digest(Path(__file__)),
        sampler_sha256=digest(here / 'sample_scoring.py'),
        model_metadata={p.name: digest(p) for p in args.model.iterdir()
            if p.name in {'config.json', 'tokenizer_config.json',
                          'model.safetensors.index.json', 'generation_config.json'}},
        packages={p: importlib.metadata.version(p) for p in
                  ['torch', 'transformers', 'accelerate', 'pyarrow']})
    (args.output / 'run_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    (args.output / 'prompt.md').write_text(system)
    (args.output / 'codebook.md').write_text(guide.read_text())
    total_started = time.monotonic()
    tokenizer = AutoTokenizer.from_pretrained(args.model, local_files_only=True,
                                              padding_side='left')
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(args.model, local_files_only=True,
        torch_dtype=torch.bfloat16, device_map={'': 0})
    model.eval()
    context_limit = min(32768, model.config.max_position_embeddings)
    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    started = time.monotonic()
    saved, failures, splits = {}, 0, 0
    with (args.output / 'predictions.jsonl').open('w', buffering=1) as output, \
         (args.output / 'errors.jsonl').open('w', buffering=1) as errors:
        def error(record, message, raw=None):
            nonlocal failures
            errors.write(json.dumps(dict(record_id=record['record_id'],
                error=message, raw_response=raw), ensure_ascii=False)+'\n')
            failures += 1

        def generate(items):
            inputs = tokenizer([text for _, text in items], padding=True,
                               add_special_tokens=False,
                               return_tensors='pt').to('cuda')
            with torch.inference_mode():
                tokens = model.generate(**inputs, **settings,
                                        pad_token_id=tokenizer.pad_token_id)
            return tokenizer.batch_decode(tokens[:, inputs.input_ids.shape[1]:],
                                          skip_special_tokens=True)

        def process(items):
            nonlocal splits
            oom = False
            try:
                responses = generate(items)
            except torch.cuda.OutOfMemoryError:
                oom = True
            if oom:
                gc.collect()
                torch.cuda.empty_cache()
                if len(items) == 1:
                    error(items[0][0], 'GPU out of memory at batch size 1')
                else:
                    splits += 1
                    middle = len(items) // 2
                    process(items[:middle])
                    process(items[middle:])
                return
            for (record, _), raw in zip(items, responses):
                try:
                    result = validate(raw.strip())
                except (ValueError, TypeError) as exc:
                    error(record, str(exc), raw)
                    continue
                result = dict(record_id=record['record_id'], **result)
                output.write(json.dumps(result, ensure_ascii=False)+'\n')
                saved[record['record_id']] = result

        pending = []
        for record in records:
            payload = {k: record[k] for k in INPUTS}
            text = tokenizer.apply_chat_template([
                dict(role='system', content=system),
                dict(role='user', content=json.dumps(payload, ensure_ascii=False))],
                tokenize=False, add_generation_prompt=True, enable_thinking=False)
            length = len(tokenizer(text, add_special_tokens=False).input_ids)
            if length + args.max_new_tokens > context_limit:
                error(record, f'Input exceeds context limit: {length}; no truncation')
                continue
            pending.append((record, text))
            if len(pending) == args.batch_size:
                process(pending)
                pending = []
                print(f'{len(saved)+failures}/{len(records)}; errors={failures}', flush=True)
        if pending:
            process(pending)
    torch.cuda.synchronize()
    elapsed = time.monotonic() - started
    review_fields = ('record_id', *INPUTS, *FIELDS)
    with (args.output / 'review.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.DictWriter(stream, fieldnames=review_fields)
        writer.writeheader()
        for record in records:
            row = {k: record[k] for k in ('record_id', *INPUTS)}
            result = saved.get(record['record_id'])
            if result:
                row.update(result)
                row['target_groups'] = json.dumps(result['target_groups'])
            writer.writerow(row)
    summary = dict(attempted=len(records), succeeded=len(saved), failed=failures,
        status='complete' if len(saved) == len(records) else 'incomplete',
        batch_size=args.batch_size, oom_splits=splits,
        seconds_excluding_model_load=round(elapsed, 3),
        total_seconds=round(time.monotonic()-total_started, 3),
        successful_records_per_second=round(len(saved)/elapsed, 4),
        peak_allocated_gpu_gib=round(torch.cuda.max_memory_allocated()/2**30, 2),
        peak_reserved_gpu_gib=round(torch.cuda.max_memory_reserved()/2**30, 2),
        gpu=torch.cuda.get_device_name(0))
    (args.output / 'summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    print(json.dumps(summary), flush=True)
    if failures:
        raise SystemExit('Inspect errors.jsonl; blank review rows are failed outputs')


if __name__ == '__main__':
    main()
