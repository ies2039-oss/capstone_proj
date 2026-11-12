"""Read October 17 exports without modifying them; run from any directory."""
import csv
import gzip
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / 'raw' / 'international_labor_usa_manifest_2026-10-17.json').read_text())
csv.field_size_limit(100_000_000)
OUT = ROOT / 'initial_eda'
OUT.mkdir(exist_ok=True)

def digest(path, compressed=False):
    h = hashlib.sha256()
    opener = gzip.open if compressed else open
    with opener(path, 'rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

keyword_path = ROOT / 'raw' / 'international_labor_usa_keywords_2026-10-17.csv.gz'
with gzip.open(keyword_path, 'rt', newline='', encoding='utf-8-sig') as source:
    keywords = list(csv.DictReader(source))
expected = {(g, k) for g, terms in MANIFEST['keyword_groups'].items() for k in terms}
actual = {(r['group'], r['keyword']) for r in keywords}
report = {'keywords': {'rows': len(keywords), 'unique_group_keyword_pairs': len(actual),
          'matches_manifest': actual == expected,
          'missing_pairs': sorted(expected - actual), 'extra_pairs': sorted(actual - expected)},
          'datasets': {}}

for kind, info in MANIFEST['files'].items():
    path = ROOT / 'raw' / (info['path'] + '.gz')
    with path.open('rb') as source:
        pointer = source.read(80).startswith(b'version https://git-lfs.github.com/spec/v1')
    if pointer:
        report['datasets'][kind] = {'status': 'Git LFS pointer; data unavailable',
                                    'manifest_rows_not_verified': info['rows']}
        continue
    years, months, subs, authors, missing, lengths = (Counter() for _ in range(6))
    scores, ids = [], set()
    rows = duplicates = invalid = outside = empty = markers = 0
    low = high = None
    with gzip.open(path, 'rt', newline='', encoding='utf-8-sig') as source:
        reader = csv.DictReader(source)
        columns = reader.fieldnames
        for row in reader:
            rows += 1
            duplicates += row['id'] in ids
            ids.add(row['id'])
            missing.update(k for k, v in row.items() if not v)
            subs[row['subreddit']] += 1
            authors[row['author']] += 1
            text = '\n'.join(row.get(k, '') for k in
                            (['title', 'selftext'] if kind == 'posts' else ['body'])).strip()
            lengths[len(text)] += 1
            empty += not text
            markers += text.casefold() in {'[deleted]', '[removed]'}
            try:
                date = datetime.fromisoformat(row['created_at'].replace('Z', '+00:00'))
                day = date.date().isoformat()
                low, high = min(low or day, day), max(high or day, day)
                outside += not (MANIFEST['requested_after'] <= day <= MANIFEST['requested_before'])
                years[str(date.year)] += 1
                months[day[:7]] += 1
            except ValueError:
                invalid += 1
            try:
                scores.append(int(row['score']))
            except ValueError:
                pass
    scores.sort()
    def length_quantile(p):
        target, count = max(1, round(p * rows)), 0
        for length, n in sorted(lengths.items()):
            count += n
            if count >= target:
                return length
    report['datasets'][kind] = {
        'status': 'read complete', 'rows': rows, 'columns': columns,
        'rows_match_manifest': rows == info['rows'], 'duplicate_ids': duplicates,
        'invalid_dates': invalid, 'outside_requested_dates': outside,
        'min_date': low, 'max_date': high,
        'date_bounds_match_manifest': [low, high] == [info['min_date_utc'], info['max_date_utc']],
        'rows_by_year_match_manifest': dict(years) == info['rows_by_year'],
        'sha256_matches_manifest': digest(path, True) == info['sha256'],
        'years': dict(sorted(years.items())), 'months': dict(sorted(months.items())),
        'top_subreddits': subs.most_common(20), 'distinct_authors_including_markers': len(authors),
        'missing_fields': dict(missing), 'empty_combined_text': empty,
        'combined_text_is_deleted_removed_marker': markers,
        'text_char_quantiles': {str(p): length_quantile(p) for p in [0.5, 0.9, 0.99]},
        'valid_score_rows': len(scores),
        'score_quantiles': {str(p): scores[round(p * (len(scores) - 1))]
                            for p in [0.5, 0.9, 0.99]} if scores else {}}
target = OUT / 'summary.json'
target.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
