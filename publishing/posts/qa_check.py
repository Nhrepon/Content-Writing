#!/usr/bin/env python3
"""QA check article HTML files against the writing brief. Usage: python qa_check.py
Checks per article: words>=1200, h2>=4, h3>=5, table>=1, faq details>=4,
internal link>=1, external link>=1, no img/iframe/jsonld/toc, no em dashes.
Prints PASS/FAIL summary + a fixable-issues list. Exit 1 if any hard fail."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "articles")
specs = json.load(open(os.path.join(HERE, "specs.json"), encoding="utf-8"))

EM_DASH = re.compile(r'\u2014|--')
CURLY = re.compile(r'[\u2018\u2019\u201c\u201d]')
BAD = re.compile(r'<img|iframe|application/ld\+json|class="toc"|class="toc-wrapper"|in this article|let\'s dive in|we\'ll explore|delve|testament|landscape of', re.I)

def check(spec):
    sid = spec["id"]
    p = os.path.join(ART, f"{sid}.html")
    if not os.path.exists(p):
        return {"id": sid, "ok": False, "err": "MISSING FILE"}
    html = open(p, encoding="utf-8").read()
    text = re.sub(r'<[^>]+>', ' ', html)
    words = len(text.split())
    h2 = len(re.findall(r'<h2', html))
    h3 = len(re.findall(r'<h3', html))
    table = html.count('<table')
    details = html.count('<details>')
    links = re.findall(r'href="(https://smartlifehubs\.com/[^"]+)"', html)
    ext = re.findall(r'href="(https?://(?!smartlifehubs\.com)[^"]+)"', html)
    internals = [l for l in links if not l.startswith('https://smartlifehubs.com/wp-')]
    issues = []
    if words < 1200: issues.append(f"words={words}<1200")
    if h2 < 4: issues.append(f"h2={h2}<4")
    if h3 < 5: issues.append(f"h3={h3}<5")
    if table < 1: issues.append(f"table={table}<1")
    if details < 4: issues.append(f"details={details}<4")
    if len(internals) < 1: issues.append(f"internal links={len(internals)}<1")
    if len(ext) < 1: issues.append(f"external links={len(ext)}<1")
    if BAD.search(html): issues.append("banned content (img/iframe/jsonld/toc/filler)")
    if EM_DASH.search(html): issues.append("em dashes found")
    if CURLY.search(html): issues.append("curly quotes found")
    if 'faq-group' not in html and details > 0: issues.append("faq not wrapped in div.faq-group")
    if 'bottom line' not in html.lower(): issues.append("no bottom line section")
    return {"id": sid, "ok": not issues, "issues": issues, "words": words,
            "h2": h2, "h3": h3, "details": details, "internal": len(internals), "ext": len(ext)}

results = [check(s) for s in specs]
fails = [r for r in results if not r["ok"]]
print(f"checked {len(results)} articles, PASS {len(results)-len(fails)}, FAIL {len(fails)}")
for r in results:
    mark = "PASS" if r["ok"] else "FAIL"
    print(f"[{mark}] id={r['id']:>3} words={r.get('words',0):>5} h2={r.get('h2',0)} h3={r.get('h3',0)} det={r.get('details',0)} int={r.get('internal',0)} ext={r.get('ext',0)} {r.get('err') or '; '.join(r.get('issues',[]))}")
sys.exit(1 if fails else 0)
