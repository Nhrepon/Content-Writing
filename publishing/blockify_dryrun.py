#!/usr/bin/env python3
"""Dry run: classify every published post as block-native or plain HTML, and test-convert
the plain ones. Writes blockify_raw.json (cache) and blockify_plan.json (results).
No writes to WordPress.
"""
import base64, importlib.util, json, os, re, sys, urllib.request

HERE = r"C:\Users\NHRepon\Desktop\content\publishing"
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
_un = CFG["username"]
_pw = CFG["app_password"]
AUTH = "Basic " + base64.b64encode((_un + ":" + _pw).encode()).decode()
UA = {"User-Agent": "curl/8.9.1"}
CACHE = os.path.join(HERE, "blockify_raw.json")
PLAN = os.path.join(HERE, "blockify_plan.json")

spec = importlib.util.spec_from_file_location("h2b", os.path.join(HERE, "html_to_blocks.py"))
h2b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h2b)


def api(path):
    r = urllib.request.Request(SITE + path)
    r.add_header("Authorization", AUTH)
    r.add_header("User-Agent", UA["User-Agent"])
    with urllib.request.urlopen(r, timeout=120) as x:
        return json.loads(x.read().decode())


# 1. collect ids
posts, page = [], 1
while True:
    try:
        d = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&_fields=id,slug,status")
    except urllib.error.HTTPError as e:
        # WP 400s once the page number exceeds the available pages.
        print(f"stopped at page {page}: {e}")
        break
    if not d:
        break
    posts += d
    page += 1
print("published posts:", len(posts), flush=True)

# 2. fetch raw content (cached)
if os.path.exists(CACHE):
    raw_map = json.load(open(CACHE, encoding="utf-8"))
else:
    raw_map = {}
for i, p in enumerate(posts):
    key = str(p["id"])
    if key not in raw_map:
        raw_map[key] = api(f"/wp-json/wp/v2/posts/{p['id']}?context=edit&_fields=content")["content"]["raw"]
    if (i + 1) % 100 == 0:
        print(f"  fetched {i+1}/{len(posts)}", flush=True)
        json.dump(raw_map, open(CACHE, "w", encoding="utf-8"))
json.dump(raw_map, open(CACHE, "w", encoding="utf-8"))
print("raw cached:", len(raw_map), flush=True)

# 3. classify + test convert
def counts(s):
    return {
        "a": len(re.findall(r"<a\b", s)),
        "img": s.count("<img"),
        "table": s.count("<table"),
        "details": s.count("<details"),
        "faqgroup": s.count("faq-group"),
        "h2": s.count("<h2"),
        "h3": s.count("<h3"),
    }

plan = []
for p in posts:
    raw = raw_map[str(p["id"])]
    rec = {"id": p["id"], "slug": p["slug"]}
    if "<!-- wp:" in raw:
        rec["kind"] = "blocks"
        plan.append(rec)
        continue
    rec["kind"] = "plain"
    if "<img" in raw:
        # Only safe if every <img> sits inside a <p> the converter keeps verbatim.
        outside = re.sub(r"<p>.*?</p>", "", raw, flags=re.S)
        if "<img" in outside:
            rec["convertible"] = False
            rec["reason"] = "standalone <img> outside <p> would be dropped"
            plan.append(rec)
            continue
    try:
        conv = h2b.convert(raw)
    except SystemExit as e:
        rec["convertible"] = False
        rec["reason"] = f"convert error: {e}"
        plan.append(rec)
        continue
    c0, c1 = counts(raw), counts(conv)
    rec["counts_before"] = c0
    rec["counts_after"] = c1
    # faq-group/<details> are SUPPOSED to disappear: they become the theme FAQ block.
    diff = {k: (c0[k], c1[k]) for k in c0 if c0[k] != c1[k] and k not in ("details", "faqgroup")}
    if c0["details"] or c0["faqgroup"]:
        if c1["details"] or c1["faqgroup"]:
            diff["faq_leftover"] = (c1["details"], c1["faqgroup"])
        if "<!-- wp:blog-pro/faq" not in conv:
            diff["missing_faq_block"] = 1
    # Guard against dropped prose: body words must survive the round-trip.
    def body_words(s):
        import html as H
        t = re.sub(r"<table>.*?</table>", "", s, flags=re.S)
        t = re.sub(r'<div class="faq-group">.*?</div>', "", t, flags=re.S)
        t = re.sub(r"<!-- wp:blog-pro/faq .*? /-->", "", t, flags=re.S)
        return len(H.unescape(re.sub(r"<[^>]+>", " ", t)).split())
    w0, w1 = body_words(raw), body_words(conv)
    rec["words_before"], rec["words_after"] = w0, w1
    if w1 < w0 * 0.95:
        diff["words_lost"] = (w0, w1)
    if diff:
        rec["convertible"] = False
        rec["reason"] = f"count drift {diff}"
    else:
        rec["convertible"] = True
        rec["raw_len"] = len(raw)
        rec["conv_len"] = len(conv)
    plan.append(rec)

json.dump(plan, open(PLAN, "w", encoding="utf-8"), indent=1)
ok = [r for r in plan if r.get("convertible")]
no = [r for r in plan if r["kind"] == "plain" and not r.get("convertible")]
print(f"already blocks: {sum(1 for r in plan if r['kind']=='blocks')}")
print(f"plain + convertible: {len(ok)}")
print(f"plain + NOT convertible: {len(no)}")
for r in no[:40]:
    print("   ", r["id"], r["slug"], "->", r.get("reason"))
