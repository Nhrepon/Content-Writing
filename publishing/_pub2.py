#!/usr/bin/env python3
"""Publish one SLH article using curl for the slow WP REST writes.

The site's media upload and post creation can take 2-3 minutes each, which blows past
urllib's default socket timeouts; curl with a generous --max-time handles it.

Usage: python _pub2.py posts/_spec_<n>.json
"""
import base64, json, os, re, struct, subprocess, sys

HERE = r"C:\Users\NHRepon\Desktop\content\publishing"
POSTS = os.path.join(HERE, "posts")
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "smartLifeExpert:" + CFG["app_password"]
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


def curl(args, timeout=420):
    r = subprocess.run(["curl", "-s", "-S", "-A", UA, "-u", AUTH,
                        "--max-time", str(timeout)] + args,
                       capture_output=True, text=True, timeout=timeout + 30)
    if r.returncode != 0:
        raise SystemExit(f"curl failed rc={r.returncode}: {r.stderr[:400]}")
    return r.stdout


def jcurl(args, timeout=420):
    out = curl(args, timeout)
    try:
        return json.loads(out)
    except Exception:
        raise SystemExit(f"non-JSON response: {out[:400]}")


existing = jcurl(["-X", "GET", f"{SITE}/wp-json/wp/v2/posts?slug={SLUG}&status=draft,publish,future,pending&_fields=id"])
if existing:
    raise SystemExit(f"SLUG EXISTS {existing}")

import urllib.parse
media = jcurl([
    "-X", "POST", f"{SITE}/wp-json/wp/v2/media?alt_text=" + urllib.parse.quote(TITLE),
    "-H", "Content-Type: image/png",
    "-H", f'Content-Disposition: attachment; filename="{SLUG}.png"',
    "--data-binary", "@" + png_path.replace("\\", "/"),
], timeout=500)
print("media", media["id"], flush=True)

tag_ids = []
for name in TAGS:
    found = jcurl(["-X", "GET", f"{SITE}/wp-json/wp/v2/tags?search={urllib.parse.quote(name)}&per_page=5"])
    tid = next((t["id"] for t in found if t["name"].lower() == name.lower()), None)
    if tid is None:
        out = curl(["-X", "POST", f"{SITE}/wp-json/wp/v2/tags",
                    "-H", "Content-Type: application/json",
                    "--data", json.dumps({"name": name})])
        try:
            tid = json.loads(out)["id"]
        except Exception:
            m = re.search(r'"term_id":(\d+)', out)
            tid = int(m.group(1)) if m else None
    if tid:
        tag_ids.append(tid)
print("tags", tag_ids, flush=True)

payload = {
    "title": TITLE, "content": CONTENT, "slug": SLUG, "status": "publish",
    "author": AUTHOR, "categories": CATS, "tags": tag_ids,
    "excerpt": META, "featured_media": media["id"],
}
jsonfile = os.path.join(POSTS, f"_payload_{SLUG}.json")
open(jsonfile, "w", encoding="utf-8").write(json.dumps(payload))
post = jcurl(["-X", "POST", f"{SITE}/wp-json/wp/v2/posts",
              "-H", "Content-Type: application/json",
              "--data-binary", "@" + jsonfile.replace("\\", "/")], timeout=500)
os.remove(jsonfile)
print("POST id", post["id"], "| status", post["status"], "|", post["link"])
if post.get("status") != "publish":
    jcurl(["-X", "PUT", f"{SITE}/wp-json/wp/v2/posts/{post['id']}",
            "-H", "Content-Type: application/json", "--data", json.dumps({"status": "publish"})])
    print("forced publish")
