#!/usr/bin/env python3
import json, os, re, sys, urllib.request, urllib.parse, base64, time
HERE=os.path.dirname(os.path.abspath(__file__))
SPECS=json.load(open(os.path.join(HERE,"posts","specs.json"),encoding="utf-8"))
CFG=json.load(open(os.path.join(HERE,"wp_config.json"),encoding="utf-8"))
SITE=CFG["site_url"].rstrip("/")
AUTH="Basic "+base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

def slugify(t):
    t=t.lower().strip()
    t=re.sub(r"[^a-z0-9\s-]","",t)
    return re.sub(r"[\s-]+","-",t).strip("-")

def api(path, method="GET", timeout=60, retries=3):
    req=urllib.request.Request(SITE+path, method=method)
    req.add_header("Authorization", AUTH)
    for i in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code==429 and i<retries-1:
                time.sleep(5); continue
            try: body=e.read().decode("utf-8","replace")
            except: body=""
            sys.stderr.write(f"HTTP {e.code} {path}: {body[:200]}\n"); return None
        except Exception as e:
            if i<retries-1:
                time.sleep(3); continue
            sys.stderr.write(f"ERR {path}: {e}\n"); return None
    return None

# collect all existing post slugs (draft+publish+pending) via paging
existing=set()
page=1
while True:
    posts=api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&status=draft,publish,pending,future,private&_fields=id,slug")
    if posts is None:
        sys.stderr.write("failed to page, stopping\n"); break
    if not posts:
        break
    for p in posts:
        existing.add(p["slug"])
    if len(posts)<100:
        break
    page+=1
    if page>200:
        break
sys.stderr.write(f"total posts fetched: {len(existing)}\n")

ids=[s["id"] for s in SPECS if 457<=s["id"]<=720]
missing=[]; present=[]
for i in ids:
    s=next(x for x in SPECS if x["id"]==i)
    slug=slugify(s["title"])
    if slug in existing:
        present.append(i)
    else:
        missing.append(i)
print("RANGE:",len(ids))
print("PRESENT on WP:",len(present))
print("MISSING on WP:",len(missing))
print("MISSING_IDS:",",".join(map(str,missing)) if missing else "NONE")
