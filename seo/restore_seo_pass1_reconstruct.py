#!/usr/bin/env python3
"""Restore pass-1 SEO changes by reverse reconstruction (revisions purged).
Pre-run state is recoverable from:
  seo_report.json   (written by seo_checker BEFORE pass 1)  -> original excerpts
  seo_fix_pass1.log (written DURING pass 1)                 -> which posts got domain swap
  deterministic transformations:
    - pass1 appended one '<h2>Related reading</h2><p>...</p>' block per post  -> remove it
    - pass1 replaced 'https://smartlifehubs.nhrepon.com' -> 'https://smartlifehubs.com'
      on flagged posts                                                        -> swap back
Usage: python restore_seo_pass1_reconstruct.py [--dry-run]
"""
import base64, json, os, re, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
SUB = "https://smartlifehubs.nhrepon.com"
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
DRY = "--dry-run" in sys.argv

MY_BLOCK = re.compile(r"\s*<h2>Related reading</h2>\s*<p>.*?</p>\s*", re.S)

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

# --- sources of pre-run truth ---
report = json.load(open(os.path.join(HERE, "seo_report.json"), encoding="utf-8"))
orig_excerpt = {r["slug"]: r["excerpt"] for r in report["per_post"]}

swap_ids = set()
for line in open(os.path.join(HERE, "seo_fix_pass1.log"), encoding="utf-8", errors="replace"):
    m = re.match(r"^OK (\d+) (\S+) domain=(\d+)", line)
    if m and m.group(3) == "1":
        swap_ids.add(int(m.group(1)))

posts = fetch_posts()
restored = skipped = err = 0
for p in posts:
    pid, slug = p["id"], p["slug"]
    c = p["content"]["rendered"]
    ex = p.get("excerpt", {}).get("rendered", "")
    changes = {}

    if MY_BLOCK.search(c):
        changes["content"] = MY_BLOCK.sub("", c).rstrip() + "\n"
    if pid in swap_ids:
        c2 = changes.get("content", c).replace(SITE + "/", SUB + "/")
        if c2 != changes.get("content", c):
            changes["content"] = c2
    if slug in orig_excerpt:
        origin = orig_excerpt[slug]
        if origin and ex != origin:
            changes["excerpt"] = origin

    if not changes:
        skipped += 1
        continue
    if DRY:
        restored += 1
        continue
    code, resp = api(f"/wp-json/wp/v2/posts/{pid}", method="PUT", payload=changes)
    if code == 200:
        restored += 1
        print("RESTORED %d %s %s" % (pid, slug[:40], ",".join(changes.keys())), flush=True)
    else:
        err += 1
        print("ERR %d %s -> %s" % (pid, slug[:40], resp), flush=True)
    time.sleep(0.1)

print("=" * 60)
print(("DRY-RUN " if DRY else "") + "posts:%d restore:%d skip:%d err:%d" % (len(posts), restored, skipped, err))