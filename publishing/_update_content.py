#!/usr/bin/env python3
"""Update the body of an existing SLH post from a local QA'd HTML file.
Usage: python _update_content.py <post_id> <article.html>
"""
import base64, json, os, sys, urllib.request

HERE = r"C:\Users\NHRepon\Desktop\content\publishing"
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
UA = "curl/8.9.1"

pid = int(sys.argv[1])
src = sys.argv[2]
sys.path.insert(0, HERE)
from html_to_blocks import convert as to_blocks

content = to_blocks(open(os.path.join(HERE, "posts", src), encoding="utf-8").read().strip())

req = urllib.request.Request(
    SITE + f"/wp-json/wp/v2/posts/{pid}",
    data=json.dumps({"content": content}).encode(),
    method="PUT",
)
req.add_header("Authorization", AUTH)
req.add_header("User-Agent", UA)
req.add_header("Content-Type", "application/json")
with urllib.request.urlopen(req, timeout=120) as r:
    post = json.loads(r.read().decode())
print("updated", post["id"], post["slug"], "chars", len(post["content"]["rendered"]))
