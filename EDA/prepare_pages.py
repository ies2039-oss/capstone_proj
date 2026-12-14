"""Package the saved dashboard for Pages without loading raw datasets."""
import argparse
import json
import posixpath
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
output = args.output
output.mkdir(parents=True, exist_ok=True)
repo = 'https://github.com/ies2039-oss/capstone_proj/blob/main/'
reports = {'Capstone_EDA_Dec11.html': 'index.html',
           'Capstone_EDA_English.html': 'Capstone_EDA_English.html'}

def rewrite_link(match):
    href = match[1]
    url = urlsplit(href)
    if not url.path or url.scheme or url.netloc:
        return match[0]
    if url.path == 'Capstone_EDA_English.html':
        return match[0]
    if url.path == '../dataset/scoring/FINAL/reconciliation.json':
        return 'href="reconciliation.json"'
    if url.path == '../dataset/labeling/FINAL/scoring_examples_review.csv':
        return 'href="' + repo + 'labeling/scoring_codebook.md#6-real-examples-one-per-score-per-axis"'
    path = posixpath.normpath(posixpath.join('EDA', url.path))
    if path == 'EDA/inference/README.md':
        path = 'labeling/inference/README.md'
        href = path
    if not (root / path).is_file():
        raise ValueError(f'Linked file is missing: {path}')
    return 'href="' + repo + path + ('#' + url.fragment if url.fragment else '') + '"'

for source, destination in reports.items():
    html = (root / 'EDA' / source).read_text()
    offsets, total = [], 0
    for line in html.splitlines(keepends=True):
        offsets.append(total)
        total += len(line)
    class Links(HTMLParser):
        def __init__(self):
            super().__init__()
            self.edits = []

        def handle_starttag(self, tag, attrs):
            if tag != 'a' or 'href' not in dict(attrs):
                return
            original = self.get_starttag_text()
            replacement = re.sub(r'href="([^"]+)"', rewrite_link, original)
            line, column = self.getpos()
            self.edits.append((offsets[line-1] + column, original, replacement))
    links = Links()
    links.feed(html)
    for start, original, replacement in reversed(links.edits):
        html = html[:start] + replacement + html[start+len(original):]
    html = html.replace('>scoring_examples_review.csv</a>',
                        '>Scoring examples in the codebook</a>')
    (output / destination).write_text(html)
report = root / 'dataset/scoring/FINAL/reconciliation.json'
reconciliation = json.loads(report.read_text())
if not reconciliation['passed']:
    raise ValueError('Scoring ID reconciliation has not passed')
(output / 'reconciliation.json').write_text(report.read_text())
(output / '.nojekyll').touch()
print(f'Prepared {output / "index.html"}; no raw records copied.')
