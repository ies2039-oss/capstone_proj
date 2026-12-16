"""Apply the dashboard type scale without modifying bundled chart libraries."""
import re

FONT = re.compile(r"font-size\s*:\s*([^;{}\"'< >\n]+(?: [^;{}\"'<>\n]+)*)", re.I)

def font_token(value):
    value = value.strip()
    if value in ('inherit', 'initial', 'unset') or 'var(' in value:
        return value
    if 'clamp(' in value:
        return 'var(--font-h1)'
    number = re.match(r'([.\d]+)(px|rem|em|%)', value)
    if not number:
        return 'var(--font-body)'
    size = float(number[1])
    if number[2] in ('rem', 'em'): size *= 16
    if number[2] == '%': size *= .16
    role = 'caption' if size <= 14 else 'body' if size <= 16 else 'h3' if size <= 18 else 'h2' if size <= 24 else 'h1'
    return 'var(--font-'+role+')'

def normalize_markup(part):
    part = FONT.sub(lambda m: 'font-size:'+font_token(m[1]), part)
    part = re.sub(r'font:\s*14px/1\.65\s+var\(--font\)',
                  'font:var(--weight-body) var(--font-body)/var(--line-body) var(--font)', part)
    part = re.sub(r'font:\s*700\s+clamp\([^;]+;',
                  'font:var(--weight-h1) var(--font-h1)/var(--line-h1) var(--font);', part)
    def inline(match):
        tag = match[0]
        def clean(style):
            value = FONT.sub('', style[2])
            value = re.sub(r'(?:^|;)\s*(?:font-weight|line-height)\s*:[^;]+', '', value)
            return style[1]+value+style[3]
        return re.sub(r'(style=["\'])(.*?)(["\'])', clean, tag)
    part = re.sub(r'<[a-z][^>]*\sstyle=[^>]*>', inline, part, flags=re.I)
    return part

def apply_typography(html, directory):
    # Protect embedded Plotly, JSON payloads, and application scripts.
    parts = re.split(r'(<script\b.*?</script>)', html, flags=re.S|re.I)
    html = ''.join(part if part.lower().startswith('<script') else normalize_markup(part) for part in parts)
    def rail(match):
        return re.sub(r'(<a\b[^>]*>)([^<]+)(</a>)', r'\1<span class="nav-label">\2</span>\3', match[0])
    html = re.sub(r'<aside class="section-nav".*?</aside>', rail, html, count=1, flags=re.S)
    html = re.sub(r'<style id="dashboard-typography">.*?</style>', '', html, flags=re.S)
    css = (directory/'dec11_typography.css').read_text()
    return html.replace('</head>', '<style id="dashboard-typography">\n'+css+'\n</style>\n</head>', 1)
