"""Benchmark batched Transformers inference on the existing validation JSONL."""
import argparse
import importlib.metadata
import json
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
from run_qwen import digest


def validate(raw, record_id):
    result = json.loads(raw)
    fields = {'record_id', 'topic_label', 'us_label', 'political_label', 'reason'}
    if not isinstance(result, dict) or set(result) != fields:
        raise ValueError('Unexpected response fields')
    if result['record_id'] != record_id:
        raise ValueError('Response ID mismatch')
    topic, geo, political = (result[k] for k in
                            ['topic_label', 'us_label', 'political_label'])
    if topic not in {'relevant', 'irrelevant', 'uncertain'}:
        raise ValueError('Invalid topic label')
    if geo not in {'US', 'mixed', 'other', 'unclear'}:
        raise ValueError('Invalid US label')
    if political not in {'political', 'non-political'}:
        raise ValueError('Invalid political label')
    if not isinstance(result['reason'], str) or not result['reason'].strip():
        raise ValueError('Missing reason')
    relevance = ('exclude' if topic == 'irrelevant' or geo == 'other' else
                 'keep' if topic == 'relevant' and geo in {'US', 'mixed'} else
                 'uncertain')
    result['relevance_decision'] = relevance
    result['filter_decision'] = 'exclude' if political == 'non-political' else relevance
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--batch-size', type=int, default=4)
    parser.add_argument('--limit', type=int, default=400)
    args = parser.parse_args()
    if min(args.batch_size, args.limit) < 1:
        parser.error('Batch size and limit must be positive')
    if not torch.cuda.is_available():
        raise RuntimeError('Run inside a Slurm GPU job')
    here = Path(__file__).resolve().parent
    prompt = here.parent / 'llm_prompt.md'
    records = [json.loads(s) for s in args.input.read_text().splitlines() if s.strip()]
    records = records[:args.limit]
    if not records or len({r['record_id'] for r in records}) != len(records):
        raise ValueError('Input must contain unique, nonempty records')
    args.output.mkdir(parents=True, exist_ok=False)
    settings = dict(do_sample=True, temperature=0.7, top_p=0.8, top_k=20,
                    max_new_tokens=256)
    manifest = dict(model=str(args.model.resolve()), batch_size=args.batch_size,
        records=len(records), seed=20261107, seed_scope='once per run',
        enable_thinking=False, settings=settings, input_sha256=digest(args.input),
        prompt_sha256=digest(prompt), runner_sha256=digest(Path(__file__)),
        pilot_runner_sha256=digest(here / 'run_qwen.py'),
        packages={p: importlib.metadata.version(p) for p in
                  ['torch', 'transformers', 'accelerate']})
    (args.output / 'run_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    (args.output / 'prompt.md').write_text(prompt.read_text())
    total_started = time.monotonic()
    tokenizer = AutoTokenizer.from_pretrained(args.model, local_files_only=True,
                                              padding_side='left')
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(args.model, local_files_only=True,
        torch_dtype=torch.bfloat16, device_map={'': 0})
    model.eval()
    context_limit = min(32768, model.config.max_position_embeddings)
    set_seed(20261107)
    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    started = time.monotonic()
    succeeded = failed = 0
    with (args.output / 'predictions.jsonl').open('w', buffering=1) as output, \
         (args.output / 'errors.jsonl').open('w', buffering=1) as errors:
        for offset in range(0, len(records), args.batch_size):
            batch, texts, lengths = [], [], []
            for record in records[offset:offset + args.batch_size]:
                payload = {k: v for k, v in record.items() if k != 'context_status'}
                text = tokenizer.apply_chat_template([
                    {'role': 'system', 'content': prompt.read_text()},
                    {'role': 'user', 'content': json.dumps(payload, ensure_ascii=False)}],
                    tokenize=False, add_generation_prompt=True, enable_thinking=False)
                length = len(tokenizer(text).input_ids)
                if length + settings['max_new_tokens'] > context_limit:
                    errors.write(json.dumps(dict(record_id=record['record_id'],
                        error=f'Input exceeds context limit: {length}; no truncation'))+'\n')
                    failed += 1
                    continue
                batch.append(record)
                texts.append(text)
                lengths.append(length)
            if not batch:
                continue
            inputs = tokenizer(texts, padding=True, return_tensors='pt').to('cuda')
            width = inputs.input_ids.shape[1]
            # Stop on OOM: keep saved batches and retry in a new run at a smaller size.
            with torch.inference_mode():
                generated = model.generate(**inputs, **settings,
                                            pad_token_id=tokenizer.pad_token_id)
            responses = tokenizer.batch_decode(generated[:, width:],
                                                 skip_special_tokens=True)
            for record, raw, length in zip(batch, responses, lengths):
                try:
                    result = validate(raw.strip(), record['record_id'])
                    result['input_tokens'] = length
                    output.write(json.dumps(result, ensure_ascii=False)+'\n')
                    succeeded += 1
                except (ValueError, TypeError, KeyError) as exc:
                    errors.write(json.dumps(dict(record_id=record['record_id'],
                        error=str(exc), raw_response=raw), ensure_ascii=False)+'\n')
                    failed += 1
            print(f'Processed {succeeded + failed}/{len(records)}; failed={failed}', flush=True)
            del inputs, generated
    torch.cuda.synchronize()
    elapsed = time.monotonic() - started
    rate = succeeded / elapsed
    summary = dict(attempted=len(records), succeeded=succeeded, failed=failed,
        batch_size=args.batch_size, seconds_excluding_model_load=round(elapsed, 3),
        total_seconds=round(time.monotonic() - total_started, 3),
        successful_records_per_second=round(rate, 4),
        peak_allocated_gpu_gib=round(torch.cuda.max_memory_allocated() / 2**30, 2),
        peak_reserved_gpu_gib=round(torch.cuda.max_memory_reserved() / 2**30, 2),
        gpu=torch.cuda.get_device_name(0),
        estimated_hours_16_gpus=round(1358038 / rate / 16 / 3600, 2) if rate else None)
    (args.output / 'summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    print(json.dumps(summary), flush=True)
    if failed:
        raise SystemExit('Inspect errors.jsonl; failures are not exclusion labels')


if __name__ == '__main__':
    main()
