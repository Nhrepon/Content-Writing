#!/usr/bin/env python3
"""Dump full content of the existing essential pages for review."""
import json, base64, urllib.request, os

cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wp_config.json")))
site = "https://smartlifehubs.nhrepon.com/"

def get(path):
    url = site.rstrip("/") + "/wp-json/wp/v2/" + path.lstrip("/")
    auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()
    req = urllib.request.Request(url, method="GET")
    req.add_header("Authorization", "Basic " + auth)
    req.add_header("User-Agent", "curl/8.9.1")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return {"__err__": e.code, "__body__": e.read().decode()[:500]}

for pid in (2, 8, 11, 13, 3):
    p = get(f"pages/{pid}?context=edit")
    if "__err__" in p:
        print(f"\n===== PAGE {pid}: ERROR {p['__err__']} =====")
        print(p["__body__"])
        continue
    content = p.get("content",{}).get("rendered","")
    import re
    text = re.sub(r"<[^>]+>", " ", content)
    text = re.sub(r"\s+", " ", text).strip()
    print(f"\n########## PAGE id={pid} slug={p.get('slug')!r} status={p.get('status')} ##########")
    print(f"TITLE: {p.get('title',{}).get('rendered')}")
    print(f"EXCERPT/meta: {p.get('excerpt',{}).get('rendered','')[:200]!r}")
    print(f"WORD COUNT: {len(text.split())}")
    print(f"APPROVED/HAS CONTENT? {len(p.get('content',{}).get('raw','') or '')} chars raw")
    print(f"--- CONTENT (first 1500 chars) ---")
    print(content[:1500])
