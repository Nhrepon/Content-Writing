#!/usr/bin/env python3
"""Publish modernised post bodies to WordPress, preserving title/slug/categories/tags/status.
For each ID:
  - reads posts/final/<id>.html (modernised body) and posts/original/<id>.meta.json
  - if the post has NO featured image: generate a title-card thumb, upload it (alt=title), attach
  - PUT title+content+featured_media to /posts/<id> (status stays publish)
  - verify the live post (status, featured_media, table/faq/ld/verdict present, no wp-block)

Usage: python publish_modern.py <id> [<id>...] [--dry-run]
"""
import base64, html, json, os, re, subprocess, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
NICHE = {5: "Fitness", 13: "Exercise", 9: "Gadgets", 91: "Workout Guides",
         172: "Weight Loss", 1: "Smart Home", 2: "Eco"}

def api(path, method="GET", payload=None, timeout=120, retries=3):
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
            raise
        except Exception as e:
            if i < retries - 1:
                time.sleep(3); continue
            raise

def split_title(t):
    """Split a title into two balanced lines (line1 / highlight) for the thumb."""
    t = t.strip()
    for sep in (":", " - ", "–"):
        if sep in t:
            a, b = t.split(sep, 1)
            if len(a) >= 10:
                return a.strip(), b.strip() or a.strip()
    words = t.split()
    k = len(words) // 2 if len(words) > 5 else max(1, len(words) - 1)
    return " ".join(words[:k]), " ".join(words[k:])

def make_thumb_spec(meta):
    line1, highlight = split_title(meta["title"])
    nid = meta["id"]
    cats = meta.get("categories") or []
    niche = NICHE.get(cats[0], "Buying Guide") if cats else "Buying Guide"
    return {"id": nid, "badge": niche.upper(),
            "line1": line1, "highlight": highlight,
            "subtitle": "Smart Life Hubs · 2026 guide",
            "cards": [], "footer": "smartlifehubs.nhrepon.com"}

def render_thumb(spec, png):
    sfile = os.path.join(HERE, f"_thumb_{spec['id']}.json")
    json.dump(spec, open(sfile, "w", encoding="utf-8"), ensure_ascii=False)
    subprocess.run([sys.executable, os.path.join(HERE, "make_thumb.py"), sfile, png],
                   check=True, capture_output=True, timeout=180)
    os.remove(sfile)

def upload_media(png, alt):
    with open(png, "rb") as f:
        data = f.read()
    req = urllib.request.Request(SITE + "/wp-json/wp/v2/media" + f"?alt_text={urllib.parse.quote(alt)}",
                                 data=data, method="POST")
    req.add_header("Authorization", AUTH)
    req.add_header("Content-Disposition", f'attachment; filename="{os.path.basename(png)}"')
    req.add_header("Content-Type", "image/png")
    req.add_header("User-Agent", "curl/8.9.1")
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode())["id"]

def process(sid, dry=False):
    final = os.path.join(HERE, "posts", "final", f"{sid}.html")
    meta = json.load(open(os.path.join(HERE, "posts", "original", f"{sid}.meta.json"), encoding="utf-8"))
    if not os.path.exists(final):
        print(f"{sid}: MISSING final file"); return
    content = open(final, encoding="utf-8").read()
    pid = meta["id"]
    # featured image
    media_id = meta.get("featured_media")
    filename = None
    if not media_id:
        spec = make_thumb_spec(meta)
        slug = meta["slug"]
        png = os.path.join(HERE, "posts", f"{slug}.png")
        if not os.path.exists(png):
            try:
                render_thumb(spec, png)
            except Exception as e:
                print(f"{pid}: THUMB FAILED {e}"); return
        filename = os.path.basename(png)
        media_id = upload_media(png, meta["title"])
    payload = {"title": meta["title"], "content": content, "featured_media": media_id}
    if dry:
        print(f"{pid}: [dry] thumb={filename or 'existing'} len={len(content)}")
        return
    post = api(f"/wp-json/wp/v2/posts/{pid}", method="PUT", payload=payload)
    # verify
    v = api(f"/wp-json/wp/v2/posts/{pid}?context=edit")
    c = v["content"]["rendered"]
    checks = {
        "status": v["status"], "featured": v.get("featured_media"),
        "cats": v.get("categories"), "tags": v.get("tags"),
        "table": bool(re.search(r"<table", c)),
        "faqgroup": 'class="faq-group"' in c,
        "verdict": bool(re.search(r"[Bb]ottom line", c)),
        "wpblock": c.count("wp-block-paragraph"), "len": len(c),
    }
    ok = (checks["status"] == "publish" and checks["featured"] == media_id
          and checks["table"] and checks["faqgroup"] and checks["verdict"]
          and checks["wpblock"] == 0)
    print(f"{pid}: {'OK' if ok else 'CHECK'} status={checks['status']} feat={checks['featured']} "
          f"tbl={checks['table']} faqgroup={checks['faqgroup']} ver={checks['verdict']} "
          f"wpblock={checks['wpblock']} len={checks['len']}")

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    for sid in args:
        try:
            process(sid, dry=dry)
        except Exception as e:
            print(f"{sid}: ERROR {e}")
