#!/usr/bin/env python3
"""Normalise FAQ sections in a final post body to a PURE-HTML faq-group:
   - converts any <section class="bp-faq wp-block-blog-pro-faq">...</section>
     into <div class="faq-group"><details><summary>Q</summary><p>A</p></details>...</div>
   - drops the embedded FAQPage JSON-LD (the theme FAQ optimiser re-adds it)
   - removes any standalone FAQPage JSON-LD script blocks
Keeps every other <script> (Article, Recipe, etc.) untouched.

Usage: python normalize_faq.py <file.html> [<file2.html> ...]
In-place rewrite. """
import html, re, sys

FAQGROUP_HEADING = "Frequently Asked Questions"

def _clean_text(s):
    s = re.sub(r'<[^>]+>', '', s)
    return html.unescape(s).strip()

def _details_q(details):
    m = re.search(r'<summary[^>]*>(.*?)</summary>', details, re.S)
    if not m:
        return None
    h = re.search(r'<h3[^>]*>(.*?)</h3>', m.group(1), re.S)
    src = h.group(1) if h else m.group(1)
    return _clean_text(src)

def _details_a(details):
    m = re.search(r'</summary>(.*?)(?:</details>|$)', details, re.S)
    if not m:
        return ""
    body = m.group(1)
    # drop the last icon span if present, then strip tags
    body = re.sub(r'<span[^>]*>.*?</span>', '', body, flags=re.S)
    return _clean_text(body)

def convert_section(sec_html):
    """sec_html: the inner body of a <section class="bp-faq ..."> ... </section>."""
    details_blocks = re.findall(r'<details[^>]*>(.*?)</details>', sec_html, re.S)
    items = []
    for d in details_blocks:
        q = _details_q(d)
        a = _details_a(d)
        if not q:
            continue
        items.append(f'<details>\n<summary>{html.escape(q, quote=True).replace("&#x27;","&#039;")}</summary>\n'
                     f'<p>{html.escape(a, quote=True).replace("&#x27;","&#039;")}</p>\n</details>')
    if not items:
        return ""
    return '<div class="faq-group">\n' + "\n".join(items) + '\n</div>'

def normalise(html_str):
    # 1) convert bp-faq sections to pure faq-group
    def repl(m):
        return convert_section(m.group(1))
    html_str = re.sub(r'<section class="bp-faq[^"]*"[^>]*>(.*?)</section>', repl, html_str, flags=re.S)
    # 1b) convert Rank-Math FAQ runs to a pure faq-group
    def esc(t):
        return html.escape(str(t), quote=True).replace("&#x27;", "&#039;")
    def strip_rm(m):
        run = m.group(0)
        qas = re.findall(r'<h3 class="rank-math-question">(.*?)</h3>\s*<div class="rank-math-answer">(.*?)</div>', run, re.S)
        if not qas:
            return ""
        items = "\n".join(
            f'<details>\n<summary>{esc(q)}</summary>\n<p>{esc(a)}</p>\n</details>' for q, a in qas)
        return '<div class="faq-group">\n' + items + '\n</div>'
    html_str = re.sub(
        r'(?:<div class="rank-math-faq-item">.*?</div>\s*</div>\s*)+', strip_rm, html_str, flags=re.S)
    # 2) drop FAQPage JSON-LD scripts (anywhere) — tolerate embedded <br/>-mangled content
    def is_faqpage(s):
        return bool(re.search(r'"@type"\s*:\s*?"FAQPage"', s))
    html_str = re.sub(
        r'<script type="application/ld\+json">.*?</script>',
        lambda m: '' if is_faqpage(m.group(0)) else m.group(0),
        html_str, flags=re.S)
    # tidy stray <p> that wrapped a removed script, and stray <br/> left inside text
    html_str = re.sub(r'<script type="application/ld\+json"><br\s*/?>(.*?)</script>', '', html_str, flags=re.S)
    html_str = re.sub(r'<p>\s*<br\s*/?>?\s*</p>', '', html_str)
    html_str = re.sub(r'<p>\s*</p>', '', html_str)
    html_str = re.sub(r'\n{3,}', '\n\n', html_str).strip() + "\n"
    return html_str

if __name__ == "__main__":
    for f in sys.argv[1:]:
        txt = open(f, encoding="utf-8").read()
        out = normalise(txt)
        open(f, "w", encoding="utf-8").write(out)
        print(f, "| faq-group:", out.count('class="faq-group"'), "| bp-faq left:", out.count("bp-faq"), "| faqpage ld left:", "FAQPage" in out)
