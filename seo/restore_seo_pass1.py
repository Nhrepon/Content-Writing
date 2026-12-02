#!/usr/bin/env python3
"""Restore pass-1 changes from WordPress revisions.
For each published post: newest revision = state right before pass1 PUT.
Restores content + excerpt from that revision. Idempotent-safe: skips identical.
Usage: python restore_seo_pass1.py [--dry-run]
"""
import base64, json, os, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
DRY = "--dry-run" in sys.argv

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

def fetch_posts():
    out, page = [], 1
    while True:
        code, b = api(f"/wp-json/wp/v2/posts?status=publish&page={page}&per_page=100&context=edit")
        if code != 200:
            print("fetch err", code); break
        out.extend(b)
        if len(b) < 100: break
        page += 1; time.sleep(0.1)
    return out

posts = fetch_posts()
restored = skipped = no_rev = err = 0
for p in posts:
    pid = p["id"]
    code, revs = api(f"/wp-json/wp/v2/posts/{pid}/revisions?per_page=1&context=edit")
    if code != 200 or not isinstance(revs, list) or not revs:
        no_rev += 1
        print("NO_REV %d %s (%s)" % (pid, p["slug"][:40], code), flush=True)
        continue
    rev = revs[0]
    old_content = rev.get("content", {}).get("rendered", "")
    old_excerpt = rev.get("excerpt", {}).get("rendered", "")
    cur_content = p.get("content", {}).get("rendered", "")
    cur_excerpt = p.get("excerpt", {}).get("rendered", "")
    payload = {}
    if old_content != cur_content: payload["content"] = old_content
    if old_excerpt != cur_excerpt: payload["excerpt"] = old_excerpt
    if not payload:
        skipped += 1
        continue
    if DRY:
        restored += 1
        continue
    c2, resp = api(f"/wp-json/wp/v2/posts/{pid}", method="PUT", payload=payload)
    if c2 == 200:
        restored += 1
        print("RESTORED %d %s (content:%s excerpt:%s)" % (pid, p["slug"][:40], "content" in payload and "Y" or "n", "excerpt" in payload and "Y" or "n"), flush=True)
    else:
        err += 1
        print("ERR %d %s -> %s" % (pid, p["slug"][:40], resp), flush=True)
    time.sleep(0.1)

print("=" * 60)
print(("DRY-RUN " if DRY else "") + "posts:%d restored:%d skipped:%d no_revision:%d err:%d" % (len(posts), restored, skipped, no_rev, err))