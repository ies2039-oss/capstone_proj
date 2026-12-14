"""Rebuild preliminary metrics in the mentor report from its label snapshot."""
import argparse
import csv
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--solver-python', default='/opt/miniconda3/bin/python')
args = p.parse_args()
root = Path(__file__).resolve().parents[1]
report = root / 'EDA/Capstone_EDA_Mentor.html'
source = root / 'dataset/scoring/full-v1/interim/labels.csv'
rows = list(csv.DictReader(source.open(encoding='utf-8-sig')))
meta = pq.read_table(root / 'dataset/labeling/FINAL/kept.parquet',
                     columns=['record_id', 'record_type', 'created_at_utc']).to_pylist()
lookup = {r['record_id']: r for r in meta}
posts = []
for row in rows:
    m = lookup[row['record_id']]
    if m['record_type'] != 'post':
        continue
    values = []
    for field in ['policy_score', 'expression_score']:
        v = row[field].strip()
        values.append(None if v.lower() in ('', 'null', 'none', 'nan') else int(v))
    posts.append((m['created_at_utc'], *values))

def metrics(records):
    x = np.array([x for _, x, _ in records if x is not None], dtype=float)
    y = [y for _, _, y in records if y is not None]
    n = len(x)
    b = None
    if n >= 100 and np.var(x) > 0:
        z = x - x.mean()
        m2, m3, m4 = [np.mean(z**k) for k in (2, 3, 4)]
        g1 = np.sqrt(n*(n-1))/(n-2) * m3/m2**1.5
        g2 = (n-1)/((n-2)*(n-3))*((n+1)*(m4/m2**2-3)+6)
        b = float((g1*g1+1)/(g2+3*(n-1)**2/((n-2)*(n-3))))
    hist = [[0]*7 for _ in range(7)]
    for _, xv, yv in records:
        if xv is not None and yv is not None:
            hist[yv+3][xv+3] += 1
    return dict(n=len(records), nx=n, ny=len(y), joint=sum(map(sum, hist)),
                b=b, meanY=sum(y)/len(y) if len(y)>=100 else None,
                extreme=100*sum(v>=2 for v in y)/len(y) if len(y)>=100 else None,
                xCounts=[int(sum(x==i)) for i in range(-3,4)], hist=hist)

quarters = []
for year in range(2015,2026):
    for q in range(1,5):
        records = [r for r in posts if r[0].year==year and (r[0].month-1)//3+1==q]
        quarters.append(dict(period=f'{year} Q{q}', **metrics(records)))
date = lambda y: datetime(y,1,20,17,tzinfo=timezone.utc)
bounds = [datetime(2015,1,1,tzinfo=timezone.utc),date(2017),date(2021),date(2025),
          datetime(2026,1,1,tzinfo=timezone.utc)]
names = ['Obama: 2009–2017 (data: 2015–2017)', 'Trump I: 2017–2021', 'Biden: 2021–2025', 'Trump II: 2025–present (data: 2025)']
regimes = [dict(name=name, **metrics([r for r in posts if a<=r[0]<b]))
           for name,a,b in zip(names,bounds,bounds[1:])]
# Solve transport over the 49 cells with Euclidean costs and unit total mass.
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
result = subprocess.run([args.solver_python,'-c',solver],
                        input=json.dumps([r['hist'] for r in regimes]),
                        text=True,capture_output=True,check=True)
out = dict(source=str(source.relative_to(root)),unit='posts only',
           quarters=quarters,regimes=regimes,wasserstein=json.loads(result.stdout))
(root/'EDA/polarization_metrics.json').write_text(json.dumps(out,indent=2)+'\n')
html = report.read_text()
html = re.sub(r'<script type="application/json" id="polarization-data">.*?</script>', '', html, flags=re.S)
marker = '<script type="application/json" id="eda-data">'
html = html.replace(marker, '<script type="application/json" id="polarization-data">'+
                    json.dumps(out)+'</script>\n'+marker, 1)
report.write_text(html)
for r in regimes:
    print(r['name'], {k:round(r[k],4) if isinstance(r[k],float) else r[k]
                      for k in ['n','nx','ny','b','meanY','extreme']})
print('W1',out['wasserstein'])
