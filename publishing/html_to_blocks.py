#!/usr/bin/env python3
"""Convert a plain-HTML SLH article body into WordPress Gutenberg block markup.

Blocks emitted:
  <!-- wp:paragraph --> ... <!-- /wp:paragraph -->
  <!-- wp:heading {"level":N} --> ... <!-- /wp:heading -->
  <!-- wp:table --> <figure class="wp-block-table">...</table></figure> <!-- /wp:table -->
  <!-- wp:list --> ... <!-- /wp:list -->
  <!-- wp:blog-pro/faq {"items":[...]} /-->   (theme block: renders details + FAQ schema)

Usage: html_to_blocks.py <in.html> [out.html]
"""
import json
import re
import sys

TOKEN = re.compile(
    r'(<p>.*?</p>'
    r'|<h[1-6][^>]*>.*?</h[1-6]>'
    r'|<table>.*?</table>'
    r'|<ul>.*?</ul>'
    r'|<ol>.*?</ol>'
    r'|<div class="faq-group">.*?</div>)',
    re.S,
)


def strip_id(tag):
    return re.sub(r'\s+id="[^"]*"', "", tag)


def parse_faq(div_html):
    items = []
    for m in re.finditer(r"<details>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*</details>", div_html, re.S):
        q = re.sub(r"<[^>]+>", "", m.group(1)).strip()
        # Keep inline HTML (links, <strong>) in the answer: the theme FAQ block renders it.
        a = re.sub(r"\s+", " ", m.group(2)).strip()
        if q and a:
            items.append({"question": q, "answer": a})
    return items


def convert(html):
    out = []
    for m in TOKEN.finditer(html):
        t = m.group(1)
        if t.startswith("<p>"):
            out.append(f"<!-- wp:paragraph -->\n{strip_id(t)}\n<!-- /wp:paragraph -->")
        elif re.match(r"<h[1-6]", t):
            lv = re.match(r"<h([1-6])", t).group(1)
            inner = re.sub(r"</?h[1-6][^>]*>", "", t).strip()
            out.append(
                f'<!-- wp:heading {{"level":{lv}}} -->\n'
                f'<h{lv} class="wp-block-heading">{inner}</h{lv}>\n'
                f"<!-- /wp:heading -->"
            )
        elif t.startswith("<table"):
            out.append(f'<!-- wp:table -->\n<figure class="wp-block-table">{t}</figure>\n<!-- /wp:table -->')
        elif t.startswith("<ul") or t.startswith("<ol"):
            out.append(f"<!-- wp:list -->\n{t}\n<!-- /wp:list -->")
        elif t.startswith('<div class="faq-group">'):
            items = parse_faq(t)
            if not items:
                raise SystemExit("FAQ block found but no <details> items parsed")
            payload = json.dumps({"items": items}, ensure_ascii=False)
            out.append(f"<!-- wp:blog-pro/faq {payload} /-->")
        else:
            raise SystemExit("unhandled token: " + t[:80])
    if not out:
        raise SystemExit("no blocks recognised")
    return "\n\n".join(out)


if __name__ == "__main__":
    src = open(sys.argv[1], encoding="utf-8").read().strip()
    result = convert(src)
    if len(sys.argv) > 2:
        open(sys.argv[2], "w", encoding="utf-8").write(result)
        print("wrote", sys.argv[2], len(result), "chars")
    else:
        print(result)
