"""Apply reader-facing layout changes to the generated dashboard."""
import re

def refine_layout(html):
    # Put section titles and their introductions before controls.
    html = re.sub(r'(<section id="metrics">)(<div class="controls">.*?</div>)(<h2 id="metrics-title">.*?</h2>)',
                  r'\1\3\2', html, count=1, flags=re.S)
    html = re.sub(r'(<h2 id="administration"[^>]*>.*?</h2>)(<div class="controls".*?</div>)(<p class="note" id="admin-mode-note"></p>)',
                  r'\1\3\2', html, count=1, flags=re.S)
    start = html.index('<section id="elections">')
    end = html.index('</section>', start)
    section = html[start:end]
    section = re.sub(r'(<div class="controls">.*?</div>)\s*(<p class="note">Policy percentages.*?</p>)',
                     r'\2\1', section, count=1, flags=re.S)
    html = html[:start]+section+html[end:]

    title = '<h3>Quarterly issue-distribution (X) shape: Sarle’s coefficient</h3>'
    html = re.sub(r'<p class="note">Sarle’s b measures.*?</p>', '', html, count=1, flags=re.S)
    explanation = ('<p class="note" id="sarle-explanation" style="font-size:16px;line-height:1.6">'
        'Sarle’s b summarizes the shape of the policy-score distribution. A larger value can suggest '
        'two peaks, but a strongly skewed distribution can also produce a high value. '
        'It does not show whether views are more restrictive or open, or how hostile people are. '
        'Read it alongside the score-distribution bars to see what drives the value. '
        'Each point uses the quarter’s non-null X scores, including zeros; values are hidden '
        'below 100 scores or when all scores are identical.</p>')
    if 'id="sarle-explanation"' not in html:
        html = html.replace(title, title+explanation, 1)
    quarter = '<h3>Policy-score distribution for a selected quarter</h3>'
    if 'id="quarter-bar-guide"' not in html:
        html = html.replace(quarter, quarter+'<p class="note" id="quarter-bar-guide">'
            'Hover over a bar to see the percentage and absolute record count.</p>', 1)
    # These are plot subtitles, so keep them directly below their titles.
    for plot in ('mean-y-plot', 'extreme-plot'):
        html = re.sub(r'(<div id="'+plot+r'" class="plot"></div>)(<p class="note">.*?</p>)',
                      r'\2\1', html, count=1, flags=re.S)
    if 'id="admin-policy-details"' not in html:
        heading = '<h3 style="margin-top:24px">Policy-score distributions by administration</h3>'
        html = html.replace(heading, '<details id="admin-policy-details" style="margin-top:24px">'
            '<summary style="font-size:18px;font-weight:700;cursor:pointer">'
            'Policy-score distributions by administration</summary>', 1)
        grid = '<div class="grid" id="regime-heatmaps" style="margin-top:14px"></div>'
        html = html.replace(grid, '</details><details id="admin-joint-details" style="margin-top:14px">'
            '<summary style="font-size:18px;font-weight:700;cursor:pointer">'
            '2D policy–expression distributions by administration</summary>'+grid+'</details>', 1)
    html = re.sub(r'<p class="note">Administration boundaries:.*?</p>', '', html, count=1, flags=re.S)
    # Move the matrix explanation above its plot, after the title.
    explanation = re.search(r'<p class="note">Each cell compares.*?</p>', html, re.S)
    if explanation:
        text = explanation[0]
        html = html.replace(text, '', 1)
        title = '<h3>2D Wasserstein W₁ between administration windows</h3>'
        html = html.replace(title, title+text, 1)
    return html
