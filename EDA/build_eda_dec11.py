"""Refresh the Dec 9 report from complete scores; preserve the earlier report."""
import csv
import base64
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

root = Path(__file__).resolve().parents[1]
source = root / 'dataset/scoring/FINAL/labels.csv'
template = root / 'EDA/Capstone_EDA_Dec9.html'
html = template.read_text()
image = base64.b64encode((root / 'EDA/research_question.png').read_bytes()).decode()
html = re.sub(r'(<img\b[^>]*\bsrc=")data:image/[^\"]+("[^>]*>)',
    lambda m: m[1] + 'data:image/png;base64,' + image + m[2], html, count=1)

def embedded(name):
    return json.loads(re.search(
        rf'<script[^>]*id="{name}"[^>]*>(.*?)</script>', html, re.S)[1])

data = embedded('eda-data')
meta = pq.read_table(root / 'dataset/labeling/FINAL/kept.parquet',
                     columns=['record_id', 'record_type', 'created_at_utc']).to_pylist()
with source.open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
ids = [r['record_id'] for r in rows]
kept_ids = [r['record_id'] for r in meta]
if len(ids) != 600442 or len(set(ids)) != len(ids):
    raise ValueError('Expected 600,442 unique scored records')
if len(set(kept_ids)) != len(meta) or set(ids) != set(kept_ids):
    raise ValueError('Score IDs must match kept.parquet exactly')
lookup = {r['record_id']: r for r in rows}
rows = [lookup[rid] for rid in kept_ids]

def score(value):
    if value.strip().lower() in ('', 'null', 'none', 'nan'):
        return np.nan
    result = int(value)
    if result not in range(-3, 4):
        raise ValueError(f'Invalid score: {value}')
    return result

x = np.array([score(r['policy_score']) for r in rows])
y = np.array([score(r['expression_score']) for r in rows])
tags = [json.loads(r['target_groups']) for r in rows]
data['groups']['unclear'] = 'Unclear target'
allowed = set(data['groups']) - {'all', 'none'}
if any(not isinstance(t, list) for t in tags):
    raise ValueError('Target groups must be lists')
unknown = np.array([any(g not in allowed for g in t) for t in tags])
data['groups']['unrecognized'] = 'Tags outside the codebook'
posts = np.array([r['record_type'] == 'post' for r in meta])
dates = [r['created_at_utc'] for r in meta]
years = np.array([d.year for d in dates])
quarters = np.array([f'{d.year} Q{(d.month-1)//3+1}' for d in dates])

def distribution(mask):
    xv, yv = x[mask], y[mask]
    valid = np.isfinite(xv) & np.isfinite(yv)
    hist = np.zeros((7, 7), dtype=int)
    np.add.at(hist, (yv[valid].astype(int)+3, xv[valid].astype(int)+3), 1)
    return dict(n=int(mask.sum()),
        policy=[int(np.sum(xv == i)) for i in range(-3, 4)],
        expression=[int(np.sum(yv == i)) for i in range(-3, 4)],
        policyMissing=int(np.isnan(xv).sum()),
        expressionMissing=int(np.isnan(yv).sum()),
        joint=hist.tolist(), jointN=int(valid.sum()))

group_masks = {g: np.array([g in t for t in tags]) for g in allowed}
group_masks['none'] = np.array([not t for t in tags])
group_masks['unrecognized'] = unknown
group_masks['all'] = np.ones(len(rows), dtype=bool)
data['scopeTitles'] = {'all': 'All scored records, 2015–2025',
    'posts': 'Scored posts, 2015–2025',
    'comments': 'Scored comments, 2015–2025'}
data['scopes'] = {name: {'groups': {
    group: distribution(mask & gm) for group, gm in group_masks.items()}}
    for name, mask in [('all', group_masks['all']), ('posts', posts),
                       ('comments', ~posts)]}
data.pop('scoreQuarters', None)
data['overview'].update(labelCount=len(rows), joined=len(rows))
data['counts'] = [dict(year=year,
    post=int(np.sum((years == year) & posts)),
    comment=int(np.sum((years == year) & ~posts)),
    postLabels=int(np.sum((years == year) & posts)),
    commentLabels=int(np.sum((years == year) & ~posts)))
    for year in range(2015, 2026)]

def metrics(mask):
    d = distribution(mask)
    xv, yv = x[mask], y[mask]
    xv, yv = xv[np.isfinite(xv)], yv[np.isfinite(yv)]
    n, b = len(xv), None
    if n >= 100 and np.var(xv) > 0:
        z = xv - xv.mean()
        m2, m3, m4 = [np.mean(z**k) for k in (2, 3, 4)]
        g1 = np.sqrt(n*(n-1))/(n-2) * m3/m2**1.5
        g2 = (n-1)/((n-2)*(n-3))*((n+1)*(m4/m2**2-3)+6)
        b = float((g1*g1+1)/(g2+3*(n-1)**2/((n-2)*(n-3))))
    return dict(n=d['n'], nx=n, ny=len(yv), joint=d['jointN'], b=b,
        meanY=float(yv.mean()) if len(yv) >= 100 else None,
        extreme=float(100*np.mean(yv >= 2)) if len(yv) >= 100 else None,
        xCounts=d['policy'], hist=d['joint'])

qmetrics = [dict(period=f'{year} Q{q}',
    **metrics(posts & (quarters == f'{year} Q{q}')))
    for year in range(2015, 2026) for q in range(1, 5)]
comment_qmetrics = [dict(period=f'{year} Q{q}',
    **metrics(~posts & (quarters == f'{year} Q{q}')))
    for year in range(2015, 2026) for q in range(1, 5)]
combined_qmetrics = [dict(period=f'{year} Q{q}',
    **metrics(quarters == f'{year} Q{q}'))
    for year in range(2015, 2026) for q in range(1, 5)]
boundary = lambda year: datetime(year, 1, 20, 17, tzinfo=timezone.utc)
bounds = [datetime(2015, 1, 1, tzinfo=timezone.utc), boundary(2017),
          boundary(2021), boundary(2025),
          datetime(2026, 1, 1, tzinfo=timezone.utc)]
regimes = [dict(name=old['name'], **metrics(posts & np.array([
    a <= date < b for date in dates])))
    for old, a, b in zip(embedded('polarization-data')['regimes'],
                         bounds, bounds[1:])]
nonzero = np.isfinite(x) & np.isfinite(y) & (x != 0) & (y != 0)
regimes_nonzero = [dict(name=r['name'], **metrics(posts & nonzero & np.array([
    a <= date < b for date in dates])))
    for r, a, b in zip(regimes, bounds, bounds[1:])]
solver = '''import json, sys
import numpy as np
from scipy.optimize import linprog
h=np.array(json.load(sys.stdin),float).reshape(-1,49)
h=h/h.sum(axis=1)[:,None]
xy=np.array([(x,y) for y in range(-3,4) for x in range(-3,4)])
c=np.linalg.norm(xy[:,None,:]-xy[None,:,:],axis=2).ravel()
a=np.zeros((98,2401))
for i in range(49):
 a[i,i*49:(i+1)*49]=1
 a[49+i,i::49]=1
out=np.zeros((len(h),len(h)))
for i in range(len(h)):
 for j in range(i+1,len(h)):
  r=linprog(c,A_eq=a,b_eq=np.r_[h[i],h[j]],bounds=(0,None),method='highs')
  if not r.success: raise RuntimeError(r.message)
  out[i,j]=out[j,i]=r.fun
print(json.dumps(out.tolist()))
'''
result = subprocess.run(['/opt/miniconda3/bin/python', '-c', solver],
    input=json.dumps([r['hist'] for r in regimes]), text=True,
    capture_output=True, check=True)
nonzero_result = subprocess.run(['/opt/miniconda3/bin/python', '-c', solver],
    input=json.dumps([r['hist'] for r in regimes_nonzero]), text=True,
    capture_output=True, check=True)
polar = dict(source=str(source.relative_to(root)), unit='posts only',
    quarters=qmetrics, commentsQuarters=comment_qmetrics,
    combinedQuarters=combined_qmetrics,
    regimes=regimes, wasserstein=json.loads(result.stdout),
    regimesNonzero=regimes_nonzero,
    wassersteinNonzero=json.loads(nonzero_result.stdout))
polar['byUnit'] = {'posts': {k: polar[k] for k in (
    'quarters', 'regimes', 'regimesNonzero', 'wasserstein', 'wassersteinNonzero')}}
for unit, mask, qs in [('comments', ~posts, comment_qmetrics),
                       ('combined', np.ones(len(posts), dtype=bool), combined_qmetrics)]:
    full = [dict(name=r['name'], **metrics(mask & np.array([
        a <= date < b for date in dates])))
        for r, a, b in zip(regimes, bounds, bounds[1:])]
    nz = [dict(name=r['name'], **metrics(mask & nonzero & np.array([
        a <= date < b for date in dates])))
        for r, a, b in zip(regimes, bounds, bounds[1:])]
    distances = []
    for rs in [full, nz]:
        solved = subprocess.run(['/opt/miniconda3/bin/python', '-c', solver],
            input=json.dumps([r['hist'] for r in rs]), text=True,
            capture_output=True, check=True)
        distances.append(json.loads(solved.stdout))
    polar['byUnit'][unit] = dict(quarters=qs, regimes=full, regimesNonzero=nz,
        wasserstein=distances[0], wassersteinNonzero=distances[1])
# Rebuild community counts for the same record-type choices, without retaining text.
community_counts, community_hits = Counter(), Counter()
h1b = re.compile(r'\bh[\s\-‐‑‒–—]*1[\s\-‐‑‒–—]*b\b', re.I)
for batch in pq.ParquetFile(root / 'dataset/labeling/FINAL/kept.parquet').iter_batches(
        batch_size=8192, columns=['record_type', 'created_at_utc', 'subreddit', 'original_text']):
    for row in batch.to_pylist():
        date = row['created_at_utc']
        if date.year < 2023:
            continue
        period = f'{date.year} Q{(date.month-1)//3+1}'
        subreddit = (row['subreddit'] or '').lower()
        key = (row['record_type'], period, subreddit)
        community_counts[key] += 1
        community_hits[key] += bool(h1b.search(row['original_text'] or ''))
data['communityByUnit'] = {}
for unit, types in [('posts', {'post'}), ('comments', {'comment'}),
                    ('combined', {'post', 'comment'})]:
    totals, subs = Counter(), Counter()
    cells, hits = Counter(), Counter()
    for (kind, period, sub), n in community_counts.items():
        if kind in types:
            totals[period] += n
            subs[sub] += n
            cells[period, sub] += n
            hits[period, sub] += community_hits[kind, period, sub]
    data['communityByUnit'][unit] = dict(
        periods=[dict(period=p, n=totals[p]) for p in data['periods']],
        communities={sub: [[cells[p, sub], hits[p, sub]] for p in data['periods']]
                     for sub, _ in subs.most_common(8)})
(root / 'EDA/polarization_metrics_Dec11.json').write_text(
    json.dumps(polar, indent=2) + '\n')
for name, value in [('eda-data', data), ('polarization-data', polar)]:
    pattern = rf'(<script[^>]*id="{name}"[^>]*>).*?(</script>)'
    html = re.sub(pattern, lambda m: m[1] + json.dumps(value) + m[2],
                  html, flags=re.S)
html = html.replace('Dec 9', 'Dec 11')
html = html.replace('Preliminary score distributions and post-level trends',
                    'Complete scoring coverage and post-level trends')
xn, yn = np.isnan(x), np.isnan(y)
null_rows = [('Policy X null', int(xn.sum())),
             ('Expression Y null', int(yn.sum())),
             ('Both axes null', int((xn & yn).sum())),
             ('Either axis null', int((xn | yn).sum()))]
null_report = ('<style>.null-summary{width:100%;max-width:620px}'
    '.null-summary th,.null-summary td{padding:6px 8px}</style>'
    '<table class="null-summary"><thead><tr>'
    '<th>Missing scores</th><th>Records</th><th>Share of all records</th>'
    '</tr></thead><tbody>' + ''.join(
        f'<tr><td>{label}</td><td>{n:,}</td><td>{100*n/len(rows):.2f}%</td></tr>'
        for label, n in null_rows) + '</tbody></table>'
    '<p>Categories overlap; “either axis” counts each record once.</p>')
html = re.sub(r'<div class="callout" style="margin-top:24px">.*?</div>',
    '<div class="callout" style="margin-top:24px">'
    '<p><strong>600,442 scored records across 2015-2025 (27,988 posts, 572,454 comments)</strong></p>'
    '<details><summary>Data quality and missing scores</summary>'
    f'{null_report}</details></div>',
    html, count=1, flags=re.S)
html = html.replace('Preliminary trends of posts', 'Trends of scored posts')
html = html.replace('Computed from 27,972 scored posts in the interim Qwen file.\n'
    'Comments are excluded because their scores cover only 2015.',
    'Computed from all 27,988 scored posts. All 572,454 comments are now '
    'scored and available in the distribution selector; these trend and '
    'administration metrics retain posts as their unit of analysis.')
html = html.replace('including those not yet scored', 'all of which are now scored')
html = html.replace('<p class="note">This is the baseline for the planned 2D Wasserstein comparisons.</p>', '')
html = html.replace('polarization_metrics.json', 'polarization_metrics_Dec11.json')
html = html.replace('compute_polarization_metrics.py', 'build_eda_dec11.py')
html = html.replace('.filter(([v])=>v==="all")', '')
html = re.sub(r'<footer>.*?</footer>',
    '<footer>Sources: dataset/scoring/FINAL/labels.csv and '
    'dataset/labeling/FINAL/kept.parquet, joined by unique record_id. '
    'Updated December 11, 2026. Dates and quarters use UTC. '
    'Findings describe selected Reddit discourse and do not establish public '
    'opinion or policy effects. <a href="../dataset/scoring/FINAL/reconciliation.json">'
    'ID reconciliation</a> · <a href="../labeling/scoring_codebook.md">'
    'Scoring codebook</a></footer>', html, flags=re.S)
pairs = [(polar['wasserstein'][i][j], i, j)
         for i in range(4) for j in range(i+1, 4)]
names = ['Obama', 'Trump I', 'Biden', 'Trump II']
hi, lo = max(pairs), min(pairs)
summary = '<ul>' + ''.join(
    f'<li><strong>{names[i]} vs. {names[j]} ({v:.3f}):</strong> '
    f'the {word} different mix of policy positions and expression.</li>'
    for (v, i, j), word in [(hi, 'most'), (lo, 'least')]) + '</ul>'
html = re.sub(r'<ul>\s*<li><strong>Biden vs\. Trump II.*?</ul>',
              '<div id="wasserstein-summary"></div>', html, count=1, flags=re.S)
html = html.replace('<p class="note">Bars use records with that axis scored. '
    'These are ordinal categories; equal numerical steps are not validated '
    'psychological distances.</p>', '')
html = html.replace('<label>Sample <select id="scope"></select></label>',
    '<label>Sample <select id="scope"></select></label>'
    '<label>Score view <select id="score-zero-mode">'
    '<option value="nonzero">Nonzero scores only</option>'
    '<option value="all">Include zero scores</option></select></label>')
html = html.replace('const nonzero=get("scope").value==="nonzero";',
                    'const nonzero=get("score-zero-mode").value==="nonzero";')
html = html.replace('d.scopes[nonzero?"all":get("scope").value]',
                    'd.scopes[get("scope").value]')
html = html.replace(',\n new Option("All labeled records (nonzero)","nonzero")', '')
html = html.replace('get("scope").addEventListener("change",scores); scores();',
    'get("scope").addEventListener("change",scores);\n'
    'get("score-zero-mode").addEventListener("change",scores); scores();')
palette = ('const xColors=["#173b69","#326c9d","#94b9d5","#818b86",'
    '"#9bcbd5","#397e99","#164d65"];\n'
    'const yColors=["#4c246e","#8054a5","#c4a6d9","#818b86",'
    '"#d9a7c7","#a25488","#6b245a"];\n')
html = html.replace('function scores(){', palette + 'function scores(){')
html = html.replace('d.scoreValues.map(v=>v<0?blue:v>0?orange:gray)',
                    '(field==="policy"?xColors:yColors)')
html = html.replace('d.scoreValues.map(x=>x<0?blue:x>0?orange:gray)', 'xColors')
html = html.replace('trend("Broad restriction (X≤−2)",blue',
                    'trend("Broadly restrict immigrant work (−3/−2)","#245c95"')
html = html.replace('trend("Limited restriction (X=−1)","#75a7cb"',
                    'trend("Tighten work rules for specific cases (−1)","#4f91cb"')
html = html.replace('trend("Limited openness (X=+1)","#d29b6a"',
                    'trend("Ease work rules for specific cases (+1)","#df9750"')
html = html.replace('trend("Broad openness (X≥2)",orange',
                    'trend("Broadly expand immigrant work access (+2/+3)","#ad4b12"')
html = html.replace('line:{color,width:2.4},marker:{size:6}',
    'line:{color,width:2.7,dash:!hostile&&indices.length===1&&indices[0]!==3?'
    '"dash":"solid"},marker:{size:7,symbol:!hostile&&indices.length===1&&'
    'indices[0]!==3?"diamond":"circle"}')
html = re.sub(r'get\("post-policy-note"\)\.textContent=exclude\?.*?;',
    'get("post-policy-note").textContent="";', html, count=1, flags=re.S)
html = html.replace('line:{color:blue},customdata:q.map',
                    'line:{color:key==="b"?xColors[1]:yColors[5]},customdata:q.map')
html = html.replace('title:{text:field==="policy"?"Restrictive ← X → Open":'
    '"Respectful ← Y → Hostile"}',
    'title:{text:field==="policy"?"Restrictive ← X → Open":'
    '"Respectful ← Y → Hostile",font:{color:field==="policy"?xColors[1]:yColors[5]}}')
sparse_rows = [r for r in qmetrics if r['period'].startswith('2022')]
sparse_note = ('<div class="callout">'
    '<p>The shaded area around 2022 means that Q1 and Q3 of 2022 have fewer '
    'than 100 valid policy scores. Their percentages can be less stable.</p>'
    '<style>.quarter-summary{width:100%;max-width:500px;table-layout:fixed}'
    '.quarter-summary th,.quarter-summary td{padding:6px 8px}</style>'
    '<div class="table-scroll"><table class="quarter-summary"><thead><tr><th>Quarter</th>'
    '<th>Scored posts</th><th>Valid X</th><th>Valid Y</th>'
    '</tr></thead><tbody>' + ''.join(
        f'<tr><td>{r["period"]}</td><td>{r["n"]}</td><td>{r["nx"]}</td>'
        f'<td>{r["ny"]}</td></tr>'
        for r in sparse_rows) + '</tbody></table></div></div>')
html = html.replace('<div class="controls"><label>Policy-score view',
                    sparse_note + '<div class="controls"><label>Policy-score view')
html = html.replace('y:cells.map(([k,n])=>n>=100?pct(k,n):null)',
                    'y:cells.map(([k,n])=>n>0?pct(k,n):null)')
html = html.replace('Each displayed point requires at least 100 eligible records;\n'
    'gaps represent smaller denominators.',
    'All quarters with a nonzero denominator are shown using their actual '
    'percentages.')
html = html.replace('{height:400,xaxis:{type:"category",tickangle:-45,dtick:2}});',
    '{height:440,uirevision:"post-time",margin:{l:65,r:35,t:30,b:115},'
    'legend:{orientation:"h",y:-.25,font:{size:15},entrywidth:.5,'
    'entrywidthmode:"fraction"},xaxis:{type:"category",tickangle:-45,dtick:2},'
    'shapes:[{type:"rect",xref:"x",yref:"paper",x0:27.5,x1:31.5,'
    'y0:0,y1:1,fillcolor:"#e6ddc4",opacity:.3,line:{width:0},layer:"below"}],'
    'annotations:[{xref:"x",yref:"paper",x:29.5,y:1.08,showarrow:false,'
    'text:"2022: low post counts; Q1/Q3 below n=100",font:{size:11}}]});')
html = html.replace('<div class="panel"><h3>Administration summary</h3>',
    '<h2 style="margin-top:28px">Administration comparison</h2>'
    '<div class="controls"><label class="inline-score-view">Score view <select id="admin-mode">'
    '<option value="nonzero">Both axes nonzero</option>'
    '<option value="all">Include zero scores</option></select></label></div>'
    '<p class="note" id="admin-mode-note"></p>'
    '<div class="panel"><h3>Administration summary</h3>')
# Replace only the administration rendering; quarterly charts stay unfiltered.
start = html.index('get("metric-table").innerHTML=')
end = html.index('</script>', start)
admin_js = (root / 'EDA/dec11_administration.js').read_text()
html = html[:start] + admin_js + '\n' + html[end:]
html = html.replace('<div id="policy-trend" class="plot"></div>',
    '<div id="policy-trend" class="plot"></div>'
    '<h3>Quarterly post counts</h3><div id="post-counts" class="plot"></div>'
    '<p class="note">Percentages use posts with a valid policy score in '
    'each quarter.</p>')
count_js = '''
plot("post-counts",[
 {name:"All posts",values:postMetrics.quarters.map(r=>r.n),color:gray},
 {name:"Posts with a policy score",values:postMetrics.quarters.map(r=>r.nx),color:xColors[1]},
 {name:"Posts expressing a policy direction",values:postMetrics.quarters.map(r=>sum(r.xCounts)-r.xCounts[3]),color:xColors[4]}
].map(r=>({type:"bar",name:r.name,x:postPeriods,y:r.values,
 marker:{color:r.color},hovertemplate:"%{x}<br>%{y:,} posts<extra>"+r.name+"</extra>"})),
 {height:300,uirevision:"post-time",barmode:"group",
 margin:{l:65,r:35,t:10,b:100},
 legend:{orientation:"h",y:-.3,font:{size:14}},
 xaxis:{type:"category",tickangle:-45,dtick:2},
 yaxis:{title:{text:"Number of posts"},ticksuffix:"",rangemode:"tozero"}});
'''
html = html.replace('postTrendView();\nget("scope")',
                    'postTrendView();\n' + count_js + '\nget("scope")')
joint_js = (root / 'EDA/dec11_joint.js').read_text()
html = html.replace('</head>', '<style>#joint-plot.heat{max-width:1040px}'
    '#joint-note{font-size:14px}</style></head>')
html, joint_replaced = re.subn(r' const z=r\.joint\.map.*?(?=\n}\s*function trend)',
              ' jointDistribution(r,nonzero);', html, count=1, flags=re.S)
if joint_replaced != 1:
    raise ValueError('Could not replace the original joint chart')
html = html.replace('function scores(){', joint_js + '\nfunction scores(){')
html = html.replace('One overall heatmap for the selected sample. '
    'Cell percentages use records with both scores available; the nonzero '
    'view excludes zero on either axis.',
    'The center shows policy and expression together. Bars above show the '
    'policy distribution; bars on the right show expression. All three '
    'views use the same complete pairs; nonzero excludes zero on either axis.')
html = html.replace('<option value="all">Show zero-score line</option>\n'
    '<option value="nonzero">Hide zero-score line</option>',
    '<option value="nonzero">Hide zero-score line</option>\n'
    '<option value="all">Show zero-score line</option>')
html = html.replace('These charts describe scored posts only. For each quarter, '
    'the denominator is all labeled posts with a valid policy score, including X = 0.',
    'These charts describe <strong>scored posts</strong> only. For each quarter, '
    'the <strong>denominator</strong> is <strong>all labeled posts with a valid '
    'policy score, including X = 0</strong>.')
html = html.replace('The shaded 2022 band marks low post counts; Q1 and Q3 '
    'have fewer than 100 valid policy scores.',
    'The shaded band around 2022 means that Q1 and Q3 of 2022 have fewer '
    'than 100 valid policy scores.')
html = html.replace('Policy direction and strength by quarter</h3>',
    'Policy direction and strength by quarter '
    '(Denominator of each point is the number of posts with a valid policy '
    'score in that quarter)</h3>')
html = html.replace('<p class="note">Percentages use posts with a valid policy '
    'score in each quarter.</p>', '')
html = html.replace('trend("Ease work rules for specific cases (+1)","#df9750",rows,[4]),\n '
    'trend("Broadly expand immigrant work access (+2/+3)","#ad4b12",rows,[5,6])',
    'trend("Broadly expand immigrant work access (+2/+3)","#ad4b12",rows,[5,6]),\n '
    'trend("Ease work rules for specific cases (+1)","#df9750",rows,[4])')
html = html.replace('</head>', '<style>#metric-table table{width:auto;max-width:100%;font-size:14px}'
    '#metric-table th{font-size:14px}#metric-table th,#metric-table td{padding:5px 7px}'
    '#metric-table th:first-child,#metric-table td:first-child{white-space:nowrap;line-height:1.3}'
    '.controls label.inline-score-view{display:flex;align-items:center;gap:10px}'
    '</style>' + '</head>')
html = html.replace('<section id="communities">', '<section id="communities" hidden>')
html = html.replace('<a href="#communities">Eight subreddits</a>', '')
html = re.sub('<a href="polarization_metrics_Dec11\\.json">Download computed values</a>\\s*·\\s*<a href="build_eda_dec11\\.py">Reproducible calculation script</a>', '', html)
destination = root / 'EDA/Capstone_EDA_Dec11.html'
html = html.replace('<h2>Trends of scored posts, 2015–2025</h2>',
                    '<h2 id="trend-title">Trends of scored posts, 2015–2025</h2>')
html = re.sub(r'(<section id="trends">.*?</h2>)\s*<p>.*?</p>',
    r'\1<p id="trend-intro"></p>', html, count=1, flags=re.S)
html = html.replace('<div class="callout"><p>The shaded area around 2022',
                    '<div class="callout" id="post-sparse-note"><p>The shaded area around 2022')
html = html.replace('<div class="controls"><label>Policy-score view',
    '<div class="controls"><label>Record type <select id="trend-unit">'
    '<option value="posts">Posts</option><option value="comments">Comments</option>'
    '<option value="combined">Posts + Comments</option>'
    '</select></label><label>Policy-score view')
html = re.sub(r'<h3>Policy direction and strength by quarter.*?</h3>',
    '<h3 id="policy-trend-title"></h3>', html, count=1)
html = html.replace('<h3>Quarterly post counts</h3>',
                    '<h3 id="count-title">Quarterly post counts</h3>')
trend_js = (root / 'EDA/dec11_trends.js').read_text()
trend_start = html.index('function postTrendView(){')
trend_end = html.index('get("scope").replaceChildren', trend_start)
html = html[:trend_start] + trend_js + '\n' + html[trend_end:]
html = html.replace('<section id="metrics"><h2>',
    '<section id="metrics"><div class="controls"><label>Record type '
    '<select id="metrics-unit"><option value="posts">Posts</option>'
    '<option value="comments">Comments</option>'
    '<option value="combined">Posts + Comments</option></select></label></div>'
    '<h2 id="metrics-title">')
html = re.sub(r'(<h2 id="metrics-title">.*?</h2>)\s*<div class="callout">.*?</div>',
    r'\1', html, count=1, flags=re.S)
html = html.replace('<div class="grid"><div class="panel"><h3>Quarterly issue-distribution',
    '<div class="grid metrics-shape-grid"><div class="panel"><h3>Quarterly issue-distribution')
html = html.replace('</head>', '<style>.metrics-shape-grid{align-items:stretch;'
    'grid-template-columns:minmax(0,1.7fr) minmax(0,1fr)}'
    '@media(max-width:760px){.metrics-shape-grid{align-items:stretch;grid-template-columns:1fr}}'
    '</style></head>')
html = html.replace('Quarterly percentage of posts expressing strong hostility (Y≥2)',
                    'Quarterly percentage expressing strong hostility (Y≥2)')
html = html.replace('mostly neutral posts', 'mostly zero-score records')
html = html.replace('The percentage of posts with a scored Y',
                    'The percentage of selected records with a scored Y')
html = html.replace('Each quarter requires at least 100 scored posts.',
                    'Each quarter requires at least 100 scored records.')
metric_start = html.index('const m=JSON.parse(document.getElementById("polarization-data")')
metric_end = html.index('</script>', metric_start)
metric_js = (root / 'EDA/dec11_metrics.js').read_text()
admin_js = (root / 'EDA/dec11_administration.js').read_text()
html = html[:metric_start] + metric_js + '\n' + admin_js + '\nmetricsView();\n' + html[metric_end:]
html = html.replace('<h3>Eight subreddits with the most retained comments</h3>',
                    '<h3 id="community-title">Eight subreddits with the most retained comments</h3>')
html = html.replace('These charts use retained comments, all of which are now scored. '
    'They show topic frequency and community composition.',
    '<span id="community-summary"></span>')
community_start = html.index('    function communitySection()')
community_end = html.index('</script>', community_start)
community_js = (root / 'EDA/dec11_community.js').read_text()
html = html[:community_start] + community_js + '\n' + html[community_end:]
plot_js = (root / 'EDA/dec11_plot.js').read_text()
html, plot_replaced = re.subn(r'function plot\(id,traces,extra=\{\}\) \{.*?\n}',
    lambda _: plot_js, html, count=1, flags=re.S)
if plot_replaced != 1:
    raise ValueError('Could not replace the chart resize handler')
html = html.replace('<main>', '<main id="overview">', 1)
html = html.replace('<h2 style="margin-top:28px">Administration comparison</h2>',
                    '<h2 id="administration" style="margin-top:28px">Administration comparison</h2>')
navigation = (root / 'EDA/dec11_navigation.html').read_text()
html = html.replace('<body>', '<body>\n' + navigation, 1)
navigation_js = (root / 'EDA/dec11_navigation.js').read_text()
html = html.replace('</body>', '<script>\n' + navigation_js + '\n</script></body>')
html = html.replace('<h2 id="administration" style="margin-top:28px">Administration comparison</h2>', '<div style="display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-top:28px"><h2 id="administration" style="margin:0">Administration comparison</h2><label class="inline-score-view">Record type <select id="admin-unit"><option value="posts">Posts</option><option value="comments">Comments</option><option value="combined" selected>Posts + Comments</option></select></label></div>')
for control in ('trend-unit', 'metrics-unit'):
    start = html.index('<select id="' + control + '"')
    end = html.index('</select>', start)
    options = html[start:end].replace('<option value="combined">', '<option value="combined" selected>')
    html = html[:start] + options + html[end:]
html = html.replace('<div style="display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-top:28px"><h2 id="administration" style="margin:0">Administration comparison</h2><label class="inline-score-view">Record type <select id="admin-unit"><option value="posts">Posts</option><option value="comments">Comments</option><option value="combined" selected>Posts + Comments</option></select></label></div><div class="controls"><label class="inline-score-view">Score view <select id="admin-mode"><option value="nonzero">Both axes nonzero</option><option value="all">Include zero scores</option></select></label></div>', '<h2 id="administration" style="margin-top:28px">Administration comparison</h2><div class="controls" style="display:flex;align-items:center;gap:20px;flex-wrap:wrap"><label class="inline-score-view">Score view <select id="admin-mode"><option value="nonzero">Both axes nonzero</option><option value="all">Include zero scores</option></select></label><label class="inline-score-view" style="font-weight:700">Record type <select id="admin-unit" style="font-weight:700"><option value="posts">Posts</option><option value="comments">Comments</option><option value="combined" selected>Posts + Comments</option></select></label></div>')
from election_cycle import election_data, add_election_section
elections = election_data(x, y, posts, dates)
html = add_election_section(html, elections, root/'EDA')
(root/'EDA/election_cycles_Dec11.json').write_text(json.dumps(elections, indent=2)+'\n')
from relevance_codebook import add_relevance_codebook
html = add_relevance_codebook(html, root)
from result_interpretations import add_interpretations
html = add_interpretations(html, root/'EDA')
html = html.replace('<div class="grid" id="regime-heatmaps"', '<h3 style="margin-top:24px">Policy-score distributions by administration</h3><div class="grid" id="admin-policy-distributions"></div>\n<div class="grid" id="regime-heatmaps"', 1)
html = html.replace('<div id="wasserstein-plot" class="plot"></div>', '<p class="note" style="font-size:16px;line-height:1.6"><strong>Upper triangle:</strong> Including zero scores · <strong>Lower triangle:</strong> Both scores nonzero. Both halves share one color scale and follow the record-type selector only.</p>\n<div id="wasserstein-plot" class="plot"></div>', 1)
html = html.replace("</head>", '<style id="section-subtitles">section>h2+p,#admin-mode-note{font-size:18px;line-height:1.6}@media(max-width:760px){section>h2+p,#admin-mode-note{font-size:16px}}</style>' + "\n</head>", 1)
from refine_dashboard_layout import refine_layout
html = refine_layout(html)
from dashboard_typography import apply_typography
html = apply_typography(html, root/"EDA")
from distribution_titles import add_distribution_counts
html = add_distribution_counts(html)
html = re.sub(r'<title>.*?</title>', '<title>U.S. Immigrant-Labor Discourse on Reddit</title>', html, count=1)
html = re.sub(r'(<header class="masthead"><div class="masthead-inner">\s*)<h1>.*?</h1>\s*<p>.*?</p>',
    lambda m: m[1]+'<h1>U.S. Immigrant-Labor Discourse on Reddit</h1>', html, count=1, flags=re.S)
destination.write_text(html)
print(json.dumps(dict(output=str(destination), records=len(rows),
    posts=int(posts.sum()), comments=int((~posts).sum()),
    policy_missing=int(np.isnan(x).sum()),
    expression_missing=int(np.isnan(y).sum()),
    most_different=hi, least_different=lo), indent=2))
