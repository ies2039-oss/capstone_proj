"""Add result-specific findings without changing dashboard aggregations."""
import re
from pathlib import Path

SECTIONS = '''
<section id="measurement-findings"><h2>What we learned from LLM scoring</h2>
<div class="panel"><h3>Zeros are stable under repeated prompting</h3>
<p>The second-pass experiment sampled 10,000 records with at least one zero score.
Among 9,897 valid outputs, three Y scores changed from zero to nonzero and 14
scores changed from zero to null. Another 103 outputs remain unresolved.
The prompt disclosed the original scores and held nonzero scores fixed:
this is a consistency check, not an independent accuracy test.</p>
<h3>Human review finds errors in both directions</h3>
<p>The final report describes expression scores changing from zero to hostility,
and from explicit respect back to zero. These findings do not support a simple
story of excessive caution. The harder task is consistently distinguishing
qualifying expression from its absence, especially with sarcasm, quotations,
multiple targets, and missing conversation context.</p>
</div></section>
<section id="overall-findings"><h2>Overall findings and research implications</h2>
<div class="panel">
<p><b>Most records have no clear direction.</b> In the pooled posts-and-comments
sample, 79.9% of valid X scores show no clear policy direction and 74.3% of valid
Y scores show no qualifying respect or hostility. Both scores are zero in 55.1%
of all retained records.</p>
<p><b>Directional discourse is asymmetric.</b> Among nonzero scores, 75.0% of X
scores favor restriction and 94.5% of Y scores express hostility. When both scores
are nonzero, 61.4% of records fall at (−2, +2), with another 10.2% at (−3, +2).</p>
<p><b>Policy bimodality and hostility follow different paths.</b> Neither measure
shows a sustained increase over 2015–2025. In the pooled sample, Sarle’s b reaches
its quarterly peak of 0.459 in 2025 Q3, while strong hostility falls from 21.3%
in Q2 to 14.3% in Q3. The two dimensions can move in opposite directions.</p>
<p><b>The dominant nonzero pattern persists across administrations.</b>
Roughly 60%–63% of jointly nonzero records fall at (−2, +2) in every term.
Including zeros, Obama and Biden differ most (W₁ = 0.223) and Biden and Trump II
are closest (0.081). Among jointly nonzero records, Trump I and Trump II are
closest (0.082).</p>
<p><b>Interpretation has limits.</b> These are descriptive patterns in the retained
Reddit corpus. They do not establish causal effects of an administration or an
election, population-wide political attitudes, or the accuracy of every label.
Human review remains essential for interpreting expression scores.</p>
<p class="note">Summary of Results and Discussion in the final report.
Figures here describe pooled posts and comments; chart findings above update
with their selectors. Both-zero administration percentages use complete X/Y
pairs, rather than all retained records.</p>
</div></section>
'''

def add_interpretations(html, directory):
    directory = Path(directory)
    if 'id="result-interpretations"' in html:
        raise ValueError('Result interpretations already installed')
    html = re.sub(r'<section id="appendix">.*?</section>', '', html, flags=re.S)
    html = re.sub(r'<li>\s*<a href="#appendix">.*?</a>\s*</li>', '', html)
    html = re.sub(r'<a href="#appendix">.*?</a>', '', html)
    # Close an incomplete hidden legacy panel in the saved report.
    html = re.sub(r'(<div class="panel" hidden><h3>Extreme hostility.*?discourse proxy,)\s*(?=<section id="metrics">)',
                  r'\1</p></div></section>\n', html, count=1, flags=re.S)
    html = html.replace('<section id="codebook">', SECTIONS+'\n<section id="codebook">', 1)
    html = html.replace('<li><a href="#codebook">',
        '<li><a href="#measurement-findings">Measurement findings</a></li>\n'
        '<li><a href="#overall-findings">Overall findings</a></li>\n'
        '<li><a href="#codebook">', 1)
    html = html.replace('</head>', '<style>.interpretation{margin:12px 0;'
        'padding:12px 16px;border-left:3px solid #93a99a;background:#f5f7f3;'
        'font-size:15px;line-height:1.6}.interpretation p{margin:6px 0}'
        '</style></head>', 1)
    script = (directory/'dec11_interpretations.js').read_text()
    html = html.replace('</body>', '<script id="result-interpretations">\n'+
                        script+'\n</script>\n</body>', 1)
    return html

if __name__ == '__main__':
    directory = Path(__file__).resolve().parent
    target = directory/'Capstone_EDA_Dec11.html'
    target.write_text(add_interpretations(target.read_text(), directory))
