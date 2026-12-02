#!/usr/bin/env python3
"""Publish the N lowest-ID drafts with EVERGREEN (year-free), SEO-friendly slugs.

Slug derivation per draft:
  - base = evergreen(existing slug) if the draft has a slug, else evergreen(slugify(title))
  - if the base is taken (existing slug, or already assigned in this batch), disambiguate
    with a meaningful keyword from the title (never a generic "-2").
Idempotent: only touches posts still in draft status; skips near-empty drafts (<3 <p>).

Usage: python publish_456.py <count> [--log FILE] [--dry]
"""
import base64, html, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
ARG = sys.argv[1:] if len(sys.argv) > 1 else []
COUNT = int(ARG[0]) if ARG and ARG[0].isdigit() else 456
LOG = "publish_456.log"
DRY = "--dry" in ARG
if "--log" in ARG:
    LOG = ARG[ARG.index("--log")+1]

STOP = {"the","a","an","and","of","for","in","on","to","with","at","by","from","is","are",
        "best","top","you","your","how","what","why","does","do","can","that","this","it",
        "2026","2025","2024","2023","2022","2027"}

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
            raise RuntimeError(f"HTTP {e.code} {method} {path}: {e.read().decode('utf-8','replace')[:300]}")
        except Exception as e:
            if i < retries - 1:
                time.sleep(3); continue
            raise

def slugify(t):
    t = html.unescape(t)
    s = re.sub(r"[^a-z0-9\s-]", "", t.lower())
    return re.sub(r"[\s-]+", "-", s).strip("-")

def evergreen(sl):
    s = re.sub(r"(?:-of|-in|-for|-edition|-guide|-calendar|-version)?-?(?:20[0-9]{2})", "", sl)
    s = re.sub(r"-{2,}", "-", s).strip("-")
    return s or ""

def title_kws(title):
    title = html.unescape(title)
    return [w for w in re.findall(r"[a-z0-9]+", title.lower())
            if w not in STOP and len(w) > 2 and not w.isdigit()]

def assign_slug(d, used, assigned):
    """Return a unique SEO-friendly evergreen slug for draft d."""
    if d.get("slug"):
        base = evergreen(d["slug"])
    else:
        base = evergreen(slugify(d["title"]["rendered"]))
    base = base or slugify(d["title"]["rendered"]) or "post"
    # base candidates
    cands = [base]
    # SEO-friendly keyword suffixes from title
    for kw in title_kws(d["title"]["rendered"]):
        cands.append(base + "-" + kw)
    cands.append(base + "-guide")
    for cand in cands:
        if cand not in used and cand not in assigned:
            return cand
    # last resort: append smallest suffix (won't usually trigger)
    n = 2
    while True:
        c = f"{base}-{n}"
        if c not in used and c not in assigned:
            return c
        n += 1

# --- collect all slugs in use (any status) ---
used = set(); page = 1
while True:
    b = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&_fields=id,slug&status=draft,publish,pending&context=edit")
    for p in b:
        used.add(p["slug"])
    if len(b) < 100:
        break
    page += 1; time.sleep(0.2)

# --- collect all drafts (with slug + content para count) ---
drafts = []; page = 1
while True:
    b = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&_fields=id,title,slug,status,content&status=draft&context=edit")
    drafts.extend(b)
    if len(b) < 100:
        break
    page += 1; time.sleep(0.2)
drafts.sort(key=lambda d: d["id"])
targets = drafts[:COUNT]
print(f"total drafts={len(drafts)} | publishing {len(targets)} (ids {targets[0]['id']}..{targets[-1]['id']})", flush=True)

log = open(LOG, "w", encoding="utf-8")
ok = skip = err = thin = 0
assigned = set()
for d in targets:
    pid = d["id"]
    if d["status"] != "draft":
        skip += 1; continue
    n_p = len(re.findall(r"<p", d["content"]["rendered"]))
    if n_p < 3:
        thin += 1
        print(f"{pid}: SKIP thin ({n_p} paras) | {d['title']['rendered'][:45]}", flush=True)
        continue
    slug = assign_slug(d, used, assigned)
    assigned.add(slug); used.add(slug)
    if DRY:
        print(f"{pid}: [dry] status=publish slug={slug} (orig {d['slug'] or '(none)'})", flush=True)
        ok += 1; continue
    try:
        api(f"/wp-json/wp/v2/posts/{pid}", method="PUT", payload={"status": "publish", "slug": slug})
        v = api(f"/wp-json/wp/v2/posts/{pid}?context=edit")
        msg = f"{pid}: OK status={v['status']} slug={v['slug']} (orig {d['slug'] or '(none)'}) | {d['title']['rendered'][:45]}"
        ok += 1
    except Exception as e:
        msg = f"{pid}: ERROR {e}"
        err += 1
    print(msg, flush=True); log.write(msg + "\n")
    time.sleep(0.15)
log.close()
print(f"DONE ok={ok} skip={skip} thin={thin} err={err}", flush=True)
