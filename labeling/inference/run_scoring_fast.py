"""Resumable scoring without generated reasons; three individual corrective retries."""
import argparse
import gc
import json
import time
from pathlib import Path
from run_scoring import INPUTS, TARGETS

FIELDS = ('policy_score', 'expression_score', 'target_groups')
from sample_scoring import digest


def strict(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f'Duplicate JSON field: {key}')
            result[key] = value
        return result
    result = json.loads(raw, object_pairs_hook=pairs)
    if not isinstance(result, dict) or set(result) != set(FIELDS):
        raise ValueError('Expected exactly policy_score, expression_score, target_groups')
    for field in FIELDS[:2]:
        value = result[field]
        if value is not None and (type(value) is not int or not -3 <= value <= 3):
            raise ValueError(f'{field} must be an integer -3 through 3 or null')
    groups = result['target_groups']
    if not isinstance(groups, list) or any(not isinstance(g, str) or g not in TARGETS for g in groups):
        raise ValueError('Invalid target_groups')
    if len(set(groups)) != len(groups):
        raise ValueError('Duplicate target groups')
    score = result['expression_score']
    if (score in (None, 0) and groups) or (score not in (None, 0) and not groups):
        raise ValueError('Target groups must correspond to a nonzero Y score')
    return result


def atomic(path, value):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, indent=2) + '\n')
    temporary.replace(path)


def recover(path):
    if not path.exists():
        return {}
    result = {}
    with path.open('r+b') as stream:
        while True:
            start = stream.tell()
            line = stream.readline()
            if not line:
                break
            try:
                row = json.loads(line)
            except ValueError:
                if stream.read():
                    raise ValueError(f'Corrupt interior checkpoint: {path}')
                stream.truncate(start)
                break
            result[row['record_id']] = row
            if not line.endswith(b'\n'):
                stream.seek(0, 2)
                stream.write(b'\n')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model', type=Path, required=True)
    p.add_argument('--input', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--prompt', type=Path, required=True)
    p.add_argument('--batch-size', type=int, default=8)
    p.add_argument('--max-new-tokens', type=int, default=256)
    args = p.parse_args()
    records = [json.loads(s) for s in args.input.open() if s.strip()]
    ids = {r['record_id'] for r in records}
    if len(ids) != len(records):
        raise ValueError('Duplicate input IDs')
    args.output.mkdir(parents=True, exist_ok=True)
    system = args.prompt.read_text()
    manifest = dict(input_sha256=digest(args.input), prompt_sha256=digest(args.prompt),
        runner_sha256=digest(Path(__file__)), model=str(args.model),
        records=len(records), batch_size=args.batch_size,
        max_new_tokens=args.max_new_tokens, retries=3, thinking=False)
    mp = args.output / 'run_manifest.json'
    if mp.exists() and json.loads(mp.read_text()) != manifest:
        raise ValueError('Resume configuration differs from original run')
    atomic(mp, manifest)
    (args.output / 'prompt.md').write_text(system)
    saved = recover(args.output / 'predictions.jsonl')
    failed = recover(args.output / 'failed.jsonl')
    failed = {k: v for k, v in failed.items() if k not in saved}
    if not (set(saved) | set(failed)) <= ids:
        raise ValueError('Checkpoint has unexpected IDs')
    for row in saved.values():
        strict(json.dumps({k: row[k] for k in FIELDS}))
    remaining = [r for r in records if r['record_id'] not in saved and r['record_id'] not in failed]
    started = time.monotonic()

    def summary(finished=False):
        value = dict(records=len(records), succeeded=len(saved), failed=len(failed),
            pending=len(records)-len(saved)-len(failed),
            status=('complete' if not failed else 'finished_with_errors') if finished else 'running',
            seconds_this_session=round(time.monotonic()-started, 2))
        atomic(args.output / 'summary.json', value)
        print(json.dumps(value), flush=True)
        return value

    if not remaining:
        summary(True)
        return
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    if not torch.cuda.is_available():
        raise RuntimeError('GPU allocation required')
    tokenizer = AutoTokenizer.from_pretrained(args.model, local_files_only=True,
                                              padding_side='left')
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(args.model, local_files_only=True,
        torch_dtype=torch.bfloat16, device_map={'': 0})
    model.eval()
    limit = min(32768, model.config.max_position_embeddings)
    outputs = (args.output / 'predictions.jsonl').open('a', buffering=1)
    errors = (args.output / 'errors.jsonl').open('a', buffering=1)
    terminal = (args.output / 'failed.jsonl').open('a', buffering=1)

    def append(stream, row):
        stream.write(json.dumps(row, ensure_ascii=False) + '\n')
        stream.flush()

    def messages(record):
        return [dict(role='system', content=system), dict(role='user',
            content=json.dumps({k: record[k] for k in INPUTS}, ensure_ascii=False))]

    def render(chat):
        return tokenizer.apply_chat_template(chat, tokenize=False,
            add_generation_prompt=True, enable_thinking=False)

    def fits(text):
        return len(tokenizer(text, add_special_tokens=False).input_ids) + args.max_new_tokens <= limit

    def generate(texts):
        inputs = tokenizer(texts, padding=True, add_special_tokens=False,
                           return_tensors='pt').to('cuda')
        with torch.inference_mode():
            tokens = model.generate(**inputs, do_sample=False,
                max_new_tokens=args.max_new_tokens, pad_token_id=tokenizer.pad_token_id)
        return tokenizer.batch_decode(tokens[:, inputs.input_ids.shape[1]:],
                                      skip_special_tokens=True)

    def fail(record, reason):
        row = dict(record_id=record['record_id'], error=reason)
        append(terminal, row)
        failed[record['record_id']] = row

    def accept(record, raw, attempt):
        try:
            result = strict(raw.strip())
        except (ValueError, TypeError) as exc:
            append(errors, dict(record_id=record['record_id'], attempt=attempt,
                                error=str(exc), raw_response=raw))
            return str(exc)
        row = dict(record_id=record['record_id'], **result)
        append(outputs, row)
        saved[record['record_id']] = row
        return None

    def retry(record, raw, error):
        chat = messages(record)
        for attempt in range(1, 4):
            chat += [dict(role='assistant', content=raw), dict(role='user', content=
                f'Output validation failed: {error}. Return corrected raw JSON only. '
                'Use exactly policy_score, expression_score, target_groups, each once. '
                'Positive numbers have no plus sign. Do not output reasons or explanations. '
                'Preserve your evidence-based judgment.')]
            text = render(chat)
            if not fits(text):
                fail(record, 'Corrective retry exceeds context; no truncation')
                return
            try:
                raw = generate([text])[0]
            except torch.cuda.OutOfMemoryError:
                gc.collect()
                torch.cuda.empty_cache()
                fail(record, 'GPU out of memory during individual retry')
                return
            error = accept(record, raw, attempt)
            if error is None:
                return
        fail(record, 'Output invalid after initial attempt and 3 corrective retries: ' + error)

    def process(items):
        try:
            responses = generate([text for _, text in items])
        except torch.cuda.OutOfMemoryError:
            gc.collect()
            torch.cuda.empty_cache()
            if len(items) == 1:
                fail(items[0][0], 'GPU out of memory at batch size 1')
            else:
                middle = len(items) // 2
                process(items[:middle])
                process(items[middle:])
            return
        for (record, _), raw in zip(items, responses):
            error = accept(record, raw, 0)
            if error is not None:
                retry(record, raw, error)

    try:
        pending = []
        for record in remaining:
            text = render(messages(record))
            if not fits(text):
                fail(record, 'Input exceeds context limit; no truncation')
                continue
            pending.append((record, text))
            if len(pending) == args.batch_size:
                process(pending)
                pending = []
                summary()
        if pending:
            process(pending)
        summary(True)
    finally:
        for stream in (outputs, errors, terminal):
            stream.close()


if __name__ == '__main__':
    main()
