"""Append approved final decisions without inventing missing criterion labels."""
import argparse
import fcntl
import hashlib
import json
import os
from collections import Counter
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, required=True)
    parser.add_argument('--reviews', type=Path, required=True)
    args = parser.parse_args()
    reviews = [json.loads(s) for s in args.reviews.read_text().splitlines() if s.strip()]
    ids = [r['record_id'] for r in reviews]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate reviewed IDs')
    for r in reviews:
        if r['filter_decision'] not in {'keep', 'exclude', 'uncertain'}:
            raise ValueError('Invalid reviewed decision')
    grouped = {}
    for r in reviews:
        grouped.setdefault(r['shard'], []).append(r)
    source_hash = hashlib.sha256(args.reviews.read_bytes()).hexdigest()
    applied = skipped = 0
    with ExitStack() as stack:
        state = {}
        # Acquire locks and validate every affected shard before writing any output.
        for shard, items in sorted(grouped.items()):
            folder = args.results / f'shard-{shard:02d}'
            lock = stack.enter_context((folder / '.lock').open('w'))
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            text = (folder / 'predictions.jsonl').read_text()
            if text and not text.endswith('\n'):
                raise ValueError(f'Shard {shard}: interrupted prediction line')
            records = [json.loads(s) for s in text.splitlines()]
            done = {r['record_id']: r for r in records}
            if len(done) != len(records):
                raise ValueError(f'Shard {shard}: duplicate saved IDs')
            latest = {}
            for line in (folder / 'errors.jsonl').read_text().splitlines():
                error = json.loads(line)
                latest[error['record_id']] = error
            summary = json.loads((folder / 'summary.json').read_text())
            for item in items:
                rid = item['record_id']
                if rid in done:
                    if done[rid]['filter_decision'] != item['filter_decision']:
                        raise ValueError(f'{rid}: existing decision conflicts with review')
                elif rid not in latest:
                    raise ValueError(f'{rid}: no matching failed input')
            pending = sum(r['record_id'] not in done for r in items)
            if len(done) + pending > summary['input_rows']:
                raise ValueError(f'Shard {shard}: output count exceeds input')
            state[shard] = (folder, done, latest, summary)
        for shard, items in sorted(grouped.items()):
            folder, done, latest, summary = state[shard]
            added = 0
            with (folder / 'predictions.jsonl').open('a') as output, \
                 (folder / 'final_decision_reviews.jsonl').open('a') as audit:
                for item in items:
                    rid = item['record_id']
                    if rid in done:
                        skipped += 1
                        continue
                    original = latest[rid]
                    try:
                        model = json.loads(original.get('raw_response') or '{}')
                    except (ValueError, TypeError):
                        model = {}
                    if not isinstance(model, dict):
                        model = {}
                    result = dict(record_id=rid, filter_decision=item['filter_decision'],
                        reason=item['reason'], label_source='assistant_review_user_approved',
                        final_decision_override=True)
                    allowed = dict(topic_label={'relevant', 'irrelevant', 'uncertain'},
                        us_label={'US', 'mixed', 'other', 'unclear'},
                        political_label={'political', 'non-political'})
                    for key, values in allowed.items():
                        value = model.get(key)
                        result[key] = value if isinstance(value, str) and value in values else None
                    # Keep original criterion values as model-only evidence, not corrected labels.
                    result['criterion_label_source'] = 'original_model; invalid/missing values null'
                    entry = dict(record_id=rid, approved_review=item,
                        original_error=original, saved_prediction=result,
                        review_file_sha256=source_hash,
                        applied_at_utc=datetime.now(timezone.utc).isoformat())
                    audit.write(json.dumps(entry, ensure_ascii=False)+'\n')
                    audit.flush()
                    os.fsync(audit.fileno())
                    output.write(json.dumps(result, ensure_ascii=False)+'\n')
                    output.flush()
                    os.fsync(output.fileno())
                    done[rid] = result
                    added += 1
                    applied += 1
            path = folder / 'summary.json'
            backup = folder / 'summary_before_final_reviews.json'
            if not backup.exists():
                backup.write_bytes(path.read_bytes())
            summary['successful_total'] = len(done)
            summary['approved_final_reviews_total'] = sum(
                r.get('label_source') == 'assistant_review_user_approved' for r in done.values())
            summary['status'] = ('complete' if len(done) == summary['input_rows']
                                 else 'incomplete')
            temp = folder / 'summary.review.tmp'
            temp.write_text(json.dumps(summary, indent=2)+'\n')
            temp.replace(path)
            print(f'Shard {shard:02d}: added {added}; {len(done)}/{summary["input_rows"]}; '
                  f'{summary["status"]}', flush=True)
    totals = Counter()
    saved = complete = 0
    for shard in range(64):
        folder = args.results / f'shard-{shard:02d}'
        seen = set()
        with (folder / 'predictions.jsonl').open() as stream:
            for line in stream:
                result = json.loads(line)
                if result['record_id'] in seen:
                    raise ValueError('Duplicate prediction after update')
                seen.add(result['record_id'])
                totals[result['filter_decision']] += 1
        saved += len(seen)
        summary = json.loads((folder / 'summary.json').read_text())
        complete += len(seen) == summary['input_rows'] and summary['status'] == 'complete'
    print(json.dumps(dict(applied=applied, already_saved=skipped,
        saved_predictions=saved, complete_shards=complete, decisions=dict(totals))))


if __name__ == '__main__':
    main()
