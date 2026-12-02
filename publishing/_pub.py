#!/usr/bin/env python3
"""Publish one SLH article from posts/articles/<slug>.html with a rendered thumb.
Usage: python _pub.py posts/_spec_<n>.json
"""
import base64, json, os, re, struct, sys, urllib.parse, urllib.request

HERE = r"C:\Users\NHRepon\Desktop\content\publishing"
POSTS = os.path.join(HERE, "posts")
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
UA = "curl/8.9.1"

spec = json.load(open(sys.argv[1], encoding="utf-8"))
TITLE, SLUG, ARTICLE = spec["title"], spec["slug"], spec["article"]
CATS, AUTHOR, TAGS = spec["categories"], spec["author"], spec["tags"]
META = spec["meta"]
assert len(META) <= 160, f"excerpt {len(META)} chars"

sys.path.insert(0, HERE)
from html_to_blocks import convert as to_blocks
CONTENT = to_blocks(open(os.path.join(POSTS, ARTICLE), encoding="utf-8").read().strip())

import make_thumb
png_path = os.path.join(POSTS, f"{SLUG}.png")
make_thumb.render(spec["thumb"] | {"id": spec["thumb"].get("id", 900)}, png_path)
w, h = struct.unpack(">II", open(png_path, "rb").read(33)[16:24])
assert (w, h) == (1280, 720), (w, h)
print("thumb", w, h, flush=True)


def api(path, method="GET", payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(SITE + path, data=data, method=method)
    r.add_header("Authorization", AUTH)
    r.add_header("User-Agent", UA)
    if payload is not None:
        r.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(r, timeout=120) as x:
        return json.loads(x.read().decode())


existing = api(f"/wp-json/wp/v2/posts?slug={SLUG}&status=draft,publish,future,pending&_fields=id")
if existing:
    sys.exit(f"SLUG EXISTS {existing}")

url = SITE + "/wp-json/wp/v2/media?alt_text=" + urllib.parse.quote(TITLE)
req = urllib.request.Request(url, data=open(png_path, "rb").read(), method="POST")
req.add_header("Authorization", AUTH)
req.add_header("User-Agent", UA)
req.add_header("Content-Disposition", f'attachment; filename="{SLUG}.png"')
req.add_header("Content-Type", "image/png")
with urllib.request.urlopen(req, timeout=180) as r:
    media = json.loads(r.read().decode())
print("media", media["id"], flush=True)

tag_ids = []
for name in TAGS:
    found = api(f"/wp-json/wp/v2/tags?search={urllib.parse.quote(name)}&per_page=5")
    tid = next((t["id"] for t in found if t["name"].lower() == name.lower()), None)
    if tid is None:
        try:
            tid = api("/wp-json/wp/v2/tags", method="POST", payload={"name": name})["id"]
        except Exception as e:
            m = re.search(r'"term_id":(\d+)', str(e))
            tid = int(m.group(1)) if m else None
    if tid:
        tag_ids.append(tid)
print("tags", tag_ids, flush=True)

post = api("/wp-json/wp/v2/posts", method="POST", payload={
    "title": TITLE, "content": CONTENT, "slug": SLUG, "status": "publish",
    "author": AUTHOR, "categories": CATS, "tags": tag_ids,
    "excerpt": META, "featured_media": media["id"]})
print("POST id", post["id"], "| status", post["status"], "|", post["link"])
if post.get("status") != "publish":
    api(f"/wp-json/wp/v2/posts/{post['id']}", method="PUT", payload={"status": "publish"})
    print("forced publish")
