#!/usr/bin/env python3
"""Assign posts to the 8 author users by category/topic. Idempotent.
Dry-run: python assign_authors.py --dry
Real:    python assign_authors.py
"""
import base64, json, os, sys, time, urllib.request, urllib.parse
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
DRY = "--dry" in sys.argv

# category_id -> author username (by topic domain), ordered MOST-SPECIFIC first
PRIORITY = [
 (13, "daniel-okoro"), (91, "daniel-okoro"),               # Exercise, Workout Guides (technique)
 (5, "james-mitchell"), (215, "james-mitchell"),            # Fitness, Fitness Tech
 (12, "rupert-doyle"), (172, "rupert-doyle"), (214, "rupert-doyle"), (225, "rupert-doyle"),  # Pelvic/Weight/Recovery/Health
 (8, "kwame-lawson"), (216, "kwame-lawson"),               # Smart Home, Home Security
 (222, "amelia-evans"), (223, "amelia-evans"), (224, "amelia-evans"),  # Beauty/Skincare, Hair, Beauty Tech
 (226, "sarah-reid"),                                       # Eco
 (227, "priya-nair"),                                       # Home & Kitchen
 # generic tech / gadget catch-alls (lowest priority)
 (9, "tommy-peterson"), (217, "tommy-peterson"), (219, "tommy-peterson"), (220, "tommy-peterson"),
 (221, "tommy-peterson"), (218, "tommy-peterson"), (228, "tommy-peterson"), (229, "tommy-peterson"),
 (1, "tommy-peterson"), (621, "tommy-peterson"),
]
DEFAULT = "tommy-peterson"

def api(path, method="GET", payload=None, timeout=90, retries=4):
    body = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(SITE + path, data=body, method=method,
                                 headers={"Authorization": AUTH, "User-Agent": "curl/8.9.1"})
    if payload is not None:
        req.add_header("Content-Type", "application/json")
    for i in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < retries - 1:
                time.sleep(6); continue
            raise RuntimeError(f"HTTP {e.code} {method} {path}: {e.read().decode('utf-8','replace')[:250]}")
        except Exception as e:
            if i < retries - 1:
                time.sleep(3); continue
            raise

# author username -> id
authors = json.load(open(os.path.join(HERE, "authors_created.json"), encoding="utf-8"))
user_ids = {u: int(v) for u, v in authors.items()}
print("authors:", user_ids, flush=True)

# fetch all published posts with categories (page through)
posts = []; page = 1
while True:
    b = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&_fields=id,categories&status=publish&context=edit")
    posts.extend(b)
    if len(b) < 100:
        break
    page += 1; time.sleep(0.2)

def pick_author(cats):
    cs = set(cats or [])
    for cid, uname in PRIORITY:
        if cid in cs:
            return uname
    return DEFAULT

assign = Counter()
assignments = {}  # id -> username
for p in posts:
    uname = pick_author(p.get("categories"))
    assignments[p["id"]] = uname
    assign[uname] += 1

print("\n=== would-assign counts (dry) ===", flush=True)
for uname in user_ids:
    print(f"  {uname:<16} -> {assign.get(uname,0):>4} posts", flush=True)

if DRY:
    print("\nDRY RUN - no changes made", flush=True)
    sys.exit(0)

# real assignment
ok = err = 0
for pid, uname in assignments.items():
    author_id = user_ids[uname]
    try:
        post = api(f"/wp-json/wp/v2/posts/{pid}", method="PUT", payload={"author": author_id})
        ok += 1
    except Exception as e:
        err += 1
        print(f"{pid}: ERR {e}", flush=True)
    time.sleep(0.15)
print(f"\nDONE assigned ok={ok} err={err}", flush=True)
