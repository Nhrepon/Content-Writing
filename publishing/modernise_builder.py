#!/usr/bin/env python3
"""Render modern SEO WordPress post bodies that match the blog-pro theme's
FAQ block (bp-faq wp-block-blog-pro-faq). Produces clean semantic HTML:
intro -> ordered sections -> comparison table -> theme FAQ block (+ FAQPage
JSON-LD) -> 'The bottom line' verdict. No TOC div, no wp-block-* classes.

Usage (imported): from modernise_builder import render, faq_block, table_html
"""
import html, json, re

def esc(t):
    """HTML-escape text, matching the theme's entity style for apostrophes."""
    return html.escape(str(t), quote=True).replace("&#x27;", "&#039;")

def p(text):
    return f"<p>{esc(text)}</p>"

def h2(text, anchor=None):
    a = f' id="{anchor}"' if anchor else ''
    return f'<h2{a}>{esc(text)}</h2>'

def h3(text, anchor=None):
    a = f' id="{anchor}"' if anchor else ''
    return f'<h3{a}>{esc(text)}</h3>'

def table_html(head, rows):
    thead = "".join(f"<th>{esc(c)}</th>" for c in head)
    tbody = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return ('<table>\n<thead>\n<tr>' + thead + '</tr>\n</thead>\n<tbody>\n'
            + tbody + '\n</tbody>\n</table>')

# ---- Theme bp-faq block (exact clone of the blog-pro output) ----
_SUMMARY = ('<summary class="flex items-center justify-between gap-4 py-4 '
            'cursor-pointer list-none [&::-webkit-details-marker]:hidden '
            'select-none group-open:pb-3 transition-all">')

def faq_block(pairs):
    """pairs: list of {q,a}. Returns a PURE-HTML FAQ section:
    <div class="faq-group"> wrapping plain <details><summary>Q</summary><p>A</p></details>.
    No theme markup, no JSON-LD (the site's theme FAQ optimiser adds that on conversion)."""
    items = []
    for it in pairs:
        q = esc(it["q"]); a = esc(it["a"])
        items.append(
            '<details>\n'
            f'<summary>{q}</summary>\n'
            f'<p>{a}</p>\n'
            '</details>'
        )
    return '<div class="faq-group">\n' + "\n".join(items) + '\n</div>'

def render_body(spec):
    """spec: {title, body:[block dicts], faq:[{q,a}], verdict:str}.
    block dicts: {t:'p'|'h2'|'h3'|'table', c:..} ; table uses {head,rows}.
    Returns the content HTML string (no <h1>)."""
    out = []
    for b in spec["body"]:
        t = b["t"]
        if t == "p":
            out.append(p(b["c"]))
        elif t == "h2":
            out.append(h2(b["c"], b.get("id")))
        elif t == "h3":
            out.append(h3(b["c"], b.get("id")))
        elif t == "table":
            out.append(table_html(b["head"], b["rows"]))
        else:
            raise ValueError("unknown block type: %s" % t)
    if spec.get("faq"):
        out.append(faq_block(spec["faq"]))
    if spec.get("verdict"):
        out.append(h2("The bottom line", "verdict"))
        out.append(p(spec["verdict"]))
    return "\n".join(out)

if __name__ == "__main__":
    # smoke test
    spec = {
        "title": "test",
        "body": [{"t": "p", "c": "Intro para."},
                 {"t": "h2", "c": "Stuff"},
                 {"t": "table", "head": ["A", "B"], "rows": [["x", "y"]]}],
        "faq": [{"q": "Q1?", "a": "A1."}],
        "verdict": "The bottom.",
    }
    print(render_body(spec))
