#!/usr/bin/env python3
"""SEO fix pass 1 — one PUT per post, three fixes:
  1. Rewrite smartlifehubs.nhrepon.com links -> smartlifehubs.com (canonical domain)
  2. Rebuild contextual 'Related reading' block (canonical link field, no /blog/ prefix)
  3. Trim meta descriptions (excerpt) longer than 165 chars -> ~152 chars at word boundary
Usage: python seo_fix_pass1.py [--dry-run]
"""
import base64, html, json, os, re, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
DRY = "--dry-run" in sys.argv
SUBDOMAIN = "smartlifehubs.nhrepon.com"

def api(path, method="GET", payload=None, timeout=90, retries=4):
    body = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(SITE + path, data=body, method=method,
                               headers={"Authorization": AUTH, "User-Agent": "curl/8.9.1",
                                        "Content-Type": "application/json"})
    for i in range(retries):
        try:
            with urllib.request.urlopen(r, timeout=timeout) as x:
                return x.status, json.loads(x.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < retries - 1:
                time.sleep(6); continue
            return e.code, e.read().decode("utf-8", "replace")[:200]
        except Exception as e:
            if i < retries - 1:
                time.sleep(3); continue
            return 500, str(e)

def fetch(status):
    out, page, sep = [], 1, ""
    while True:
        code, b = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&status={status}&context=edit")
        if code != 200:
            print("fetch err", code); break
        out.extend(b)
        if len(b) < 100: break
        page += 1; time.sleep(0.12)
    return out

def strip(t):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))).strip()

pub = fetch("publish")

def remove_related(c):
    return re.sub(r"(?s)\s*<h2>Related reading</h2>\s*<p>.*?</p>\s*", "", c).rstrip()

def related(p, n=3, allp=pub):
    pt = set(re.findall(r"[a-z]+", strip(p["title"]["rendered"]).lower()))
    pcat = set(p.get("categories") or [])
    scored = []
    for q in allp:
        if q["id"] == p["id"]: continue
        qt = set(re.findall(r"[a-z]+", strip(q["title"]["rendered"]).lower()))
        ov = len(pt & qt)
        sc = ov * 3 + (2 if (pcat & set(q.get("categories") or [])) else 0)
        if sc > 0: scored.append((sc, q))
    scored.sort(key=lambda x: -x[0])
    sel = [q for s, q in scored if s > 0][:n]
    if len(sel) < n:
        samecat = [q for q in allp if q["id"] != p["id"] and (pcat & set(q.get("categories") or [])) and q not in sel]
        sel += samecat[:n - len(sel)]
    return sel

def build_block(qs):
    parts = []
    for q in qs:
        lnk = q.get("link") or (SITE + "/" + q["slug"] + "/")
        parts.append('<a href="%s">%s</a>' % (lnk, strip(q["title"]["rendered"])))
    return "\n<h2>Related reading</h2>\n<p>" + " · ".join(parts) + "</p>"

def trim_excerpt(raw):
    txt = strip(raw)
    if len(txt) <= 165: return None
    cut = txt[:152].rsplit(" ", 1)[0].rstrip(",.;:-")
    return cut + "…"

fix_domain = fix_related = fix_desc = 0
changed = []
for p in pub:
    c = p["content"]["rendered"]
    orig = c
    n1 = n2 = 0
    # 1. domain swap
    if SUBDOMAIN in c:
        c = c.replace("https://" + SUBDOMAIN, SITE)
        n1 += 1
    # 2. related block rebuild (contextual, canonical links)
    rels = related(p)
    if rels:
        newc = remove_related(c) + build_block(rels)
        if newc != c:
            c, n2 = newc, 1
    # 3. excerpt trim
    new_ex = trim_excerpt(p.get("excerpt", {}).get("rendered", "") or "")
    changed.append((p["id"], p["slug"], n1, n2, new_ex is not None))
    if n1 or n2 or new_ex is not None:
        payload = {}
        if n1 or n2: payload["content"] = c
        if new_ex is not None: payload["excerpt"] = new_ex
        if DRY:
            continue
        code, resp = api(f"/wp-json/wp/v2/posts/{p['id']}", method="PUT", payload=payload)
        if code == 200:
            print("OK %d %s domain=%d related=%d desc=%s" % (p["id"], p["slug"][:40], n1, n2, new_ex is not None), flush=True)
        else:
            print("ERR %d %s -> %s" % (p["id"], p["slug"], resp), flush=True)
        time.sleep(0.1)

for pid, slug, n1, n2, d in changed:
    if n1: fix_domain += 1
    if n2: fix_related += 1
    if d: fix_desc += 1
print("=" * 60)
print(("DRY-RUN " if DRY else "") + "posts: %d" % len(pub))
print("domain-swap posts: %d | related-rebuild posts: %d | excerpt-trim posts: %d" % (fix_domain, fix_related, fix_desc))