#!/usr/bin/env python3
import json, urllib.request, urllib.parse, base64, re, sys
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = "."
CFG = json.load(open("wp_config.json", encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
SPECS = json.load(open("posts/specs.json", encoding="utf-8"))

def slugify(t):
    t = t.lower().strip()
    t = re.sub(r"[^a-z0-9\s-]", "", t)
    return re.sub(r"[\s-]+", "-", t).strip("-")

def check(rec):
    i, sl = rec
    req = urllib.request.Request(SITE + f"/wp-json/wp/v2/posts?slug={urllib.parse.quote(sl)}&status=draft,publish,pending")
    req.add_header("Authorization", AUTH)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.loads(r.read())
        if not d:
            return (i, sl, "MISSING")
        p = d[0]
        has_content = bool(p.get("content", {}).get("rendered", "").strip())
        has_media = bool(p.get("featured_media"))
        return (i, sl, f"OK c={has_content} m={has_media}")
    except Exception as e:
        return (i, sl, "ERR:" + str(e)[:80])

specs = [s for s in SPECS if 721 <= s["id"] <= 985]
recs = [(s["id"], slugify(s["title"])) for s in specs]
print(f"Checking {len(recs)} specs in 721-985 ...", flush=True)

missing, errs, ok = [], [], []
with ThreadPoolExecutor(max_workers=12) as ex:
    for res in as_completed([ex.submit(check, r) for r in recs]):
        i, sl, st = res.result()
        if st == "MISSING":
            missing.append(i)
        elif st.startswith("ERR"):
            errs.append((i, st))
        else:
            ok.append(i)

print(f"OK={len(ok)} MISSING={len(missing)} ERR={len(errs)}", flush=True)
if missing:
    print("MISSING_IDS=" + ",".join(map(str, sorted(missing))), flush=True)
if errs:
    print("ERR_IDS=" + ",".join(f"{i}:{s}" for i, s in errs[:20]), flush=True)
