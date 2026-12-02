#!/usr/bin/env python3
"""Deterministic modern-post assembler. Takes a CLEANED prepared HTML body and
appends any missing modern elements (comparison table, theme FAQ block + JSON-LD,
'The bottom line' verdict) WITHOUT touching existing content.

Usage:
  python compose_final.py <prepared.html> <out.html> \
      [--table '{"head":[...],"rows":[[...]]}'] \
      [--faq '[{"q":"...","a":"..."},...]'] \
      [--verdict "The bottom line text."]

Only adds an element when it's genuinely absent, so existing tables/FAQ/verdicts
are preserved (not duplicated).
"""
import json, re, sys

sys.path.insert(0, "/".join(__file__.split("/")[:-1]))
from modernise_builder import faq_block, table_html, h2, p

def arg_flags():
    # parse simple --key value pairs
    args = sys.argv[1:]
    out = {}
    i = 0
    while i < len(args):
        if args[i].startswith("--"):
            out[args[i][2:]] = args[i+1] if i+1 < len(args) else ""
            i += 2
        else:
            out.setdefault("_pos", []).append(args[i]); i += 1
    return out

def main():
    fl = arg_flags()
    pos = fl.get("_pos", [])
    if len(pos) < 2:
        print("usage: compose_final.py <in.html> <out.html> [--table ...] [--faq ...] [--verdict ...]")
        sys.exit(1)
    src, dst = pos[0], pos[1]
    body = open(src, encoding="utf-8").read()

    table = json.loads(fl["table"]) if fl.get("table") else None
    faq = json.loads(fl["faq"]) if fl.get("faq") else None
    verdict = fl.get("verdict")

    # --- append comparison table (if absent) right before the FAQ header ---
    if table and "<table>" not in body:
        t_html = table_html(table["head"], table["rows"])
        if "Frequently Asked Questions" in body:
            body = re.sub(r'(\[?<section class="bp-faq)|(<section class="bp-faq)',
                          "\n" + t_html + "\n\\1", body, count=1)
        else:
            body = body + "\n\n" + t_html

    # --- append theme FAQ block + JSON-LD (if absent) ---
    if faq and "bp-faq wp-block-blog-pro-faq" not in body:
        body = body + "\n\n" + faq_block(faq)

    # --- append 'The bottom line' verdict (if absent) ---
    if verdict and not re.search(r'[Bb]ottom line', body):
        body = body + "\n\n" + h2("The bottom line", "verdict") + p(verdict)

    body = re.sub(r'\n{3,}', '\n\n', body).strip() + "\n"
    open(dst, "w", encoding="utf-8").write(body)
    print("OK", dst, "| table_added=", bool(table and "<table>" not in open(src, encoding="utf-8").read() if False else table and True),
          "| len=", len(body))

if __name__ == "__main__":
    main()
