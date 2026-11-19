"""Label pilot JSONL on one GPU; save each result and resume successful records."""
import argparse
import hashlib
import importlib.metadata
import json
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True, type=Path)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--limit', type=int, default=100)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error('--limit must be positive')
    if not torch.cuda.is_available():
        raise RuntimeError('No CUDA GPU allocated; run through Slurm')
    here = Path(__file__).resolve().parent
    guide, prompt = here.parent / 'inclusion_rule.md', here.parent / 'llm_prompt.md'
    records = [json.loads(line) for line in args.input.read_text().splitlines() if line.strip()]
    ids = [r['record_id'] for r in records]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate input record IDs')
    args.output.mkdir(parents=True, exist_ok=True)
    settings = dict(enable_thinking=False, do_sample=True, temperature=0.7,
                    top_p=0.8, top_k=20, max_new_tokens=256, seed=20261107)
    provenance = {'model': str(args.model.resolve()), 'input_sha256': digest(args.input),
        'guide_sha256': digest(guide), 'prompt_sha256': digest(prompt),
        'runner_sha256': digest(Path(__file__)), 'settings': settings,
        'model_metadata_sha256': {p.name: digest(p) for p in args.model.iterdir()
            if p.name in {'config.json', 'model.safetensors.index.json', 'tokenizer_config.json'}},
        'packages': {p: importlib.metadata.version(p) for p in ['torch', 'transformers', 'accelerate']}}
    manifest = args.output / 'run_manifest.json'
    if manifest.exists():
        if json.loads(manifest.read_text()) != provenance:
            raise ValueError('Run configuration changed; choose a new output directory')
    elif any(args.output.iterdir()):
        raise ValueError('Output has files without a manifest; choose a new directory')
    else:
        manifest.write_text(json.dumps(provenance, indent=2) + '\n')
        (args.output / 'guide.md').write_text(guide.read_text())
        (args.output / 'prompt.md').write_text(prompt.read_text())
    predictions = args.output / 'predictions.jsonl'
    done = set()
    if predictions.exists():
        for line in predictions.read_text().splitlines():
            result = json.loads(line)  # Stop rather than silently ignore damaged output.
            done.add(result['record_id'])
    pending = [r for r in records if r['record_id'] not in done][:args.limit]
    if not pending:
        print('No pending records', flush=True)
        return
    tokenizer = AutoTokenizer.from_pretrained(args.model, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(args.model, local_files_only=True,
        torch_dtype=torch.bfloat16, device_map={'': 0})
    model.eval()
    context_limit = min(32768, model.config.max_position_embeddings)
    system = prompt.read_text()
    started = time.monotonic()
    succeeded = failed = 0
    with predictions.open('a', buffering=1) as output, \
            (args.output / 'errors.jsonl').open('a', buffering=1) as errors:
        for record in pending:
            tick = time.monotonic()
            raw = None
            try:
                # A stable per-record seed also makes resumed sampling reproducible.
                seed = int(hashlib.sha256(record['record_id'].encode()).hexdigest()[:8], 16)
                set_seed((seed + settings['seed']) % (2 ** 32))
                model_record = {
                    key: value for key, value in record.items()
                    if key != "context_status"
                }
                text = tokenizer.apply_chat_template([
                    {'role': 'system', 'content': system},
                    {'role': 'user', 'content': json.dumps(model_record, ensure_ascii=False)}],
                    tokenize=False, add_generation_prompt=True, enable_thinking=False)
                inputs = tokenizer(text, return_tensors='pt').to('cuda')
                length = inputs.input_ids.shape[1]
                if length + settings['max_new_tokens'] > context_limit:
                    raise ValueError(f'Input exceeds context limit: {length} tokens; no truncation')
                generation = {k: v for k, v in settings.items()
                              if k not in {'enable_thinking', 'seed'}}
                with torch.inference_mode():
                    generated = model.generate(**inputs, **generation,
                        pad_token_id=tokenizer.eos_token_id)
                tokens = generated[0, length:]
                raw = tokenizer.decode(tokens, skip_special_tokens=True).strip()
                result = json.loads(raw)
                required = {'record_id', 'topic_label', 'us_label', 'political_label', 'reason'}
                if not isinstance(result, dict) or set(result) != required:
                    raise ValueError('Unexpected response fields')
                if result['record_id'] != record['record_id']:
                    raise ValueError('Response ID mismatch')
                topic, geography = result['topic_label'], result['us_label']
                if topic not in {'relevant', 'irrelevant', 'uncertain'}:
                    raise ValueError('Invalid topic label')
                if geography not in {'US', 'mixed', 'other', 'unclear'}:
                    raise ValueError('Invalid US label')
                if result['political_label'] not in {'political', 'non-political'}:
                    raise ValueError('Invalid political label')
                if not isinstance(result['reason'], str) or not result['reason'].strip():
                    raise ValueError('Missing reason')
                relevance_decision = (
                    'exclude' if topic == 'irrelevant' or geography == 'other' else
                    'keep' if topic == 'relevant' and geography in {'US', 'mixed'} else
                    'uncertain')
                decision = ('exclude' if result['political_label'] == 'non-political'
                            else relevance_decision)
                result.update(filter_decision=decision,
                    relevance_decision=relevance_decision, input_tokens=length,
                    output_tokens=len(tokens), seconds=round(time.monotonic()-tick, 3))
                output.write(json.dumps(result, ensure_ascii=False) + '\n')
                succeeded += 1
                print(f'{record["record_id"]}: {decision}, {result["political_label"]}', flush=True)
            except Exception as exc:
                failed += 1
                errors.write(json.dumps({'record_id': record['record_id'],
                    'error': str(exc), 'raw_response': raw}, ensure_ascii=False) + '\n')
                print(f'{record["record_id"]}: ERROR {exc}', flush=True)
                if isinstance(exc, torch.cuda.OutOfMemoryError):
                    raise
    summary = {'attempted': len(pending), 'succeeded': succeeded, 'failed': failed,
        'successful_total': len(done) + succeeded, 'input_total': len(records),
        'seconds_excluding_model_load': round(time.monotonic()-started, 3),
        'gpu': torch.cuda.get_device_name(0)}
    (args.output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary), flush=True)
    if failed:
        raise SystemExit('Some records failed; inspect errors.jsonl before rerunning')


if __name__ == '__main__':
    main()
