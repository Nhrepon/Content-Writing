#!/usr/bin/env python3
"""Assign topical authors (by category) to all scheduled 'future' posts,
so they publish with the correct E-E-A-T byline. Same mapping as published posts.
Run in background.
"""
import base64, json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
AUTHORS = {"james-mitchell": 4, "kwame-lawson": 5, "sarah-reid": 6, "amelia-evans": 7,
           "rupert-doyle": 8, "tommy-peterson": 9, "priya-nair": 10, "daniel-okoro": 11}
# category_id -> author (most-specific first)
PRIORITY = [
 (13, "daniel-okoro"), (91, "daniel-okoro"),
 (5, "james-mitchell"), (215, "james-mitchell"),
 (12, "rupert-doyle"), (172, "rupert-doyle"), (214, "rupert-doyle"), (225, "rupert-doyle"),
 (8, "kwame-lawson"), (216, "kwame-lawson"),
 (222, "amelia-evans"), (223, "amelia-evans"), (224, "amelia-evans"),
 (226, "sarah-reid"), (227, "priya-nair"),
 (9, "tommy-peterson"), (217, "tommy-peterson"), (219, "tommy-peterson"), (220, "tommy-peterson"),
 (221, "tommy-peterson"), (218, "tommy-peterson"), (228, "tommy-peterson"), (229, "tommy-peterson"),
 (1, "tommy-peterson"), (621, "tommy-peterson"),
]
DEFAULT = "tommy-peterson"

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
            if e.code == 429 and i < retries-1: time.sleep(6); continue
            return e.code, e.read().decode("utf-8","replace")[:200]
        except Exception as e:
            if i < retries-1: time.sleep(3); continue
            return 500, str(e)

def fetch(status):
    out, page, = [], 1
    while True:
        code, b = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&_fields=id,categories&status={status}&context=edit")
        out.extend(b if isinstance(b, list) else [])
        if len(b) < 100: break
        page += 1; time.sleep(0.12)
    return out

def pick(cats):
    cs = set(cats or [])
    for cid, a in PRIORITY:
        if cid in cs: return AUTHORS[a]
    return AUTHORS[DEFAULT]

posts = fetch("future")
print("future posts to author:", len(posts), flush=True)
ok = err = 0
for p in posts:
    aid = pick(p.get("categories"))
    code, resp = api(f"/wp-json/wp/v2/posts/{p['id']}", method="PUT", payload={"author": aid})
    if code == 200: ok += 1
    else: err += 1; print("ERR %d %s %s" % (p["id"], code, str(resp)[:80]), flush=True)
    time.sleep(0.08)
print("DONE ok=%d err=%d" % (ok, err), flush=True)
