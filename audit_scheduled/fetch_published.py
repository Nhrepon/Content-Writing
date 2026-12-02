#!/usr/bin/env python3
"""Fetch recently PUBLISHED posts (last N days) into published_raw.json.

Schema mirrors future_raw.json so rewrite_pipeline.py --published can consume it.

Usage:
  python fetch_published.py --days 30
"""
import argparse, base64, json, os, time
from datetime import datetime, timedelta, timezone
import urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.dirname(HERE)
CFG = json.load(open(os.path.join(CONTENT, "wp.json"), encoding="utf-8"))[0]
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
HDR = {"Authorization": AUTH, "User-Agent": "curl/8.9.1"}


def wp(path):
    req = urllib.request.Request(SITE + path, headers=HDR)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=30)
    a = ap.parse_args()
    after = (datetime.now(timezone.utc) - timedelta(days=a.days)).strftime("%Y-%m-%dT%H:%M:%S")
    out, page = [], 1
    while True:
        code, j = wp(f"/wp-json/wp/v2/posts?status=publish&after={after}&per_page=100&page={page}&context=edit&_fields=id,slug,date_gmt,title,content,featured_media,categories")
        if code != 200:
            if code == 400 and "rest_post_invalid_page_number" in str(j):
                break
            print(f"page {page} FAIL {code} {j}"); break
        out.extend(j)
        if len(j) < 100:
            break
        page += 1
        time.sleep(0.3)
    keep = [{"id": r["id"], "slug": r["slug"], "date_gmt": r["date_gmt"],
             "title": r["title"], "content": r["content"],
             "featured_media": r.get("featured_media"), "categories": r.get("categories") or []}
            for r in out]
    json.dump(keep, open(os.path.join(HERE, "published_raw.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"fetched {len(keep)} published posts (after {after}) -> published_raw.json")


if __name__ == "__main__":
    main()
