"""Embed the current relevance rubric without changing its definitions."""
import subprocess

def add_relevance_codebook(html, root):
    source = root/'labeling/inference/corpus_prompt.md'
    content = subprocess.run(['pandoc', '--from=gfm', '--to=html'],
        input=source.read_text(), text=True, capture_output=True, check=True).stdout
    paragraph = ('<p>X measures policy direction: restrictive (−3) to open (+3). '
        'Y measures expression toward people:\nexplicit respect (−3) to hostility (+3). '
        'Zero and missing scores have different meanings.</p>')
    html = html.replace(paragraph, '')
    html = html.replace('Read the full scoring codebook used for this run', 'Policy and expression scoring codebook')
    section = ('<details class="panel" id="relevance-codebook">'
        '<summary>Relevance-labeling codebook: topic, geography, and political content</summary>'
        '<p>Final inclusion requires topic = relevant, geography = US or mixed, '
        'and political content = political.</p>'
        '<div class="codebook-content">'+content+'</div>'
        '<p class="note">Source: <a href="../labeling/inference/corpus_prompt.md">'
        'Current corpus-labeling rubric</a>. '
        '<a href="../labeling/inclusion_rule.md">Topic and geography guide</a>.</p>'
        '</details>')
    marker='<section id="codebook"><h2>How the Qwen scores are defined</h2>'
    if marker not in html:
        raise ValueError('Codebook section heading not found')
    return html.replace(marker, '<section id="codebook"><h2>Labeling and scoring codebooks</h2>'+section, 1)
