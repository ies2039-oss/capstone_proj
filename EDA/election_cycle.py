"""Monthly election-cycle summaries using the dashboard's original scores."""
import json
from pathlib import Path
import numpy as np

YEARS = (2016, 2020, 2024)
MONTHS = ('May', 'June', 'July', 'August', 'September', 'October', 'November')

def election_data(x, y, posts, dates):
    years = np.array([d.year for d in dates])
    months = np.array([d.month for d in dates])
    result = {}
    for unit, mask in [('posts', posts), ('comments', ~posts),
                       ('combined', np.ones(len(x), dtype=bool))]:
        cycles = []
        for year in YEARS:
            rows = []
            for month, name in enumerate(MONTHS, 5):
                selected = mask & (years == year) & (months == month)
                xv, yv = x[selected], y[selected]
                n, nx, ny = len(xv), int(np.isfinite(xv).sum()), int(np.isfinite(yv).sum())
                restrict, opened, hostile = int((xv < 0).sum()), int((xv > 0).sum()), int((yv >= 2).sum())
                rows.append(dict(month=name, n=n, nx=nx, ny=ny,
                    restrictive=restrict, open=opened, hostile=hostile,
                    restrictivePct=100*restrict/nx if nx else None,
                    openPct=100*opened/nx if nx else None,
                    hostilePct=100*hostile/ny if ny else None))
            cycles.append(dict(year=year, months=rows))
        result[unit] = dict(cycles=cycles, takeaways=takeaways(cycles))
    return result

def takeaways(cycles):
    def join(years):
        return str(years[0]) if len(years) == 1 else ', '.join(map(str, years[:-1]))+' and '+str(years[-1])
    def describe(label, changes, tolerance=0):
        up = [year for year, change in changes if change > tolerance]
        down = [year for year, change in changes if change < -tolerance]
        flat = [year for year, change in changes if abs(change) <= tolerance]
        parts = []
        if up: parts.append('increases in '+join(up))
        if down: parts.append('decreases in '+join(down))
        if flat: parts.append('is nearly unchanged in '+join(flat))
        return label+' '+(', '.join(parts[:-1])+', and '+parts[-1] if len(parts)>1 else parts[0])+'.'
    volume, policy, hostility = [], [], []
    for cycle in cycles:
        year, rows = cycle['year'], cycle['months']
        first, last = rows[0], rows[-1]
        volume.append((year, 100*(last['n']/first['n']-1)))
        policy.append((year, last['restrictivePct']-first['restrictivePct']))
        hostility.append((year, last['hostilePct']-first['hostilePct']))
    volume_note = ('Volume rises in every cycle.' if all(v > 5 for _, v in volume)
        else 'There is no consistent increase across all three cycles.')
    policy_note = ('This compares the endpoints, rather than implying a steady monthly increase.'
        if all(v > 0 for _, v in policy) else
        'The direction of change differs across election cycles.')
    hostility_note = ('Hostility rises in all three cycles.'
        if all(v > 0 for _, v in hostility) else
        'Hostility rises in some election years, but not consistently across all three.')
    return dict(
        volume=describe('From May to November, discussion volume', volume, 5)+' '+volume_note,
        policy=describe('From May to November, the restrictive share', policy)+' '+policy_note,
        hostility=describe('From May to November, strong hostility', hostility)+' '+hostility_note)

def add_election_section(html, data, directory):
    section = (directory/'dec11_election.html').read_text()
    script = (directory/'dec11_election.js').read_text()
    payload = json.dumps(data, allow_nan=False)
    html = html.replace('<section id="communities"', section+'\n<section id="communities"', 1)
    html = html.replace('</body>', '<script type="application/json" id="election-data">'+payload+
        '</script>\n<script>\n'+script+'\n</script>\n</body>', 1)
    html = html.replace('<li><a href="#administration">Administrations</a></li>',
        '<li><a href="#administration">Administrations</a></li>\n  <li><a href="#elections">Elections</a></li>', 1)
    # Navigation must discover the new section link before collecting targets.
    return html

if __name__ == '__main__':
    import csv
    import pyarrow.parquet as pq
    directory = Path(__file__).resolve().parent
    root = directory.parent
    meta = pq.read_table(root/'dataset/labeling/FINAL/kept.parquet',
        columns=['record_id', 'record_type', 'created_at_utc']).to_pylist()
    with (root/'dataset/scoring/FINAL/labels.csv').open(encoding='utf-8-sig') as f:
        lookup = {r['record_id']: r for r in csv.DictReader(f)}
    def score(v):
        return float(v) if v.strip().lower() not in ('', 'null', 'none', 'nan') else np.nan
    x = np.array([score(lookup[r['record_id']]['policy_score']) for r in meta])
    y = np.array([score(lookup[r['record_id']]['expression_score']) for r in meta])
    data = election_data(x, y, np.array([r['record_type']=='post' for r in meta]),
                         [r['created_at_utc'] for r in meta])
    target = directory/'Capstone_EDA_Dec11.html'
    html = target.read_text()
    if 'id="election-data"' in html:
        raise ValueError('Election section already exists; use the full dashboard builder')
    target.write_text(add_election_section(html, data, directory))
    (directory/'election_cycles_Dec11.json').write_text(json.dumps(data, indent=2)+'\n')
    print(json.dumps({unit: rows['takeaways'] for unit, rows in data.items()}, indent=2))
