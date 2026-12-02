#!/usr/bin/env python3
"""Re-check every published post: is the stored content block-native or plain HTML?"""
import base64, json, os, urllib.request

HERE = r"C:\Users\NHRepon\Desktop\content\publishing"
cfg = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = cfg["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode((cfg["username"] + ":" + cfg["app_password"]).encode()).decode()
UA = {"User-Agent": "curl/8.9.1"}
OUT = os.path.join(HERE, "blockify_audit.json")


def api(p):
    r = urllib.request.Request(SITE + p, headers={"Authorization": AUTH, **UA})
    with urllib.request.urlopen(r, timeout=90) as x:
        return json.loads(x.read().decode())


ids, page = [], 1
while True:
    try:
        d = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&_fields=id,slug")
    except urllib.error.HTTPError:
        break
    if not d:
        break
    ids += d
    page += 1
print("posts", len(ids), flush=True)

blocks, plain = 0, []
for n, p in enumerate(ids, 1):
    raw = api(f"/wp-json/wp/v2/posts/{p['id']}?context=edit&_fields=content")["content"]["raw"]
    if "<!-- wp:" in raw:
        blocks += 1
    else:
        plain.append({"id": p["id"], "slug": p["slug"]})
    if n % 100 == 0:
        print(f"  {n}/{len(ids)} blocks={blocks} plain={len(plain)}", flush=True)

json.dump({"total": len(ids), "blocks": blocks, "plain": plain}, open(OUT, "w", encoding="utf-8"), indent=1)
print("DONE blocks:", blocks, "plain:", len(plain))
for x in plain:
    print("   PLAIN", x["id"], x["slug"])
