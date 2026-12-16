"""Show the active marginal sample sizes in distribution titles."""
import re

def add_distribution_counts(html):
    replacement = '''  get(field).closest(".panel").querySelector("h3").textContent=
   (field==="policy"?"Policy: restrictive ↔ open":"Expression: respectful ↔ hostile")+
   " (n = "+fmt(n)+")";
  get(field+"-note").textContent="";'''
    html, count = re.subn(r'  get\(field\+"-note"\)\.textContent=nonzero\?.*?(?=\n \})',
                          lambda _: replacement, html, count=1, flags=re.S)
    if count != 1:
        raise ValueError('Marginal distribution sample-size note not found')
    return html
