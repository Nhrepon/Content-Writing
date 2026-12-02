#!/usr/bin/env python3
"""Post to WordPress using the REST API + Application Password.

Reads credentials from wp_config.json (same folder).
Usage:
  python wp_post.py --title "My Title" --content "Body html" [--status draft|publish]
  python wp_post.py --file post.md            # markdown file -> title from # heading, body = rest
  python wp_post.py --title "T" --content "C" --cats "News,Tutorials" --tags "wp,api"
"""
import argparse
import base64
import json
import os
import sys
import urllib.request
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(HERE, "wp_config.json")


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    if cfg.get("app_password", "").startswith("REPLACE_"):
        sys.exit("ERROR: app_password not set in wp_config.json")
    return cfg


def wp_post(cfg, title, content, status="draft", categories=None, tags=None):
    api = cfg["site_url"].rstrip("/") + "/wp-json/wp/v2/posts"
    auth = base64.b64encode(
        f'{cfg["username"]}:{cfg["app_password"]}'.encode("utf-8")
    ).decode("ascii")

    payload = {
        "title": title,
        "content": content,
        "status": status,
    }
    if categories:
        payload["categories"] = categories  # list of int IDs
    if tags:
        payload["tags"] = tags              # list of int IDs

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(api, data=data, method="POST")
    req.add_header("Authorization", "Basic " + auth)
    req.add_header("Content-Type", "application/json")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            out = json.loads(resp.read().decode("utf-8"))
        print(f"OK  id={out.get('id')} status={out.get('status')}")
        print(f"Link: {out.get('link')}")
        return out
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        sys.exit(f"HTTP {e.code}: {body}")
    except Exception as e:
        sys.exit(f"ERROR: {e}")


def md_to_title_body(text):
    lines = text.splitlines()
    title = ""
    for i, ln in enumerate(lines):
        if ln.startswith("# "):
            title = ln[2:].strip()
            body = "\n".join(lines[i + 1:]).strip()
            return title, body
    # fallback: first line as title
    if lines:
        return lines[0].strip(), "\n".join(lines[1:]).strip()
    return "Untitled", ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--title")
    ap.add_argument("--content")
    ap.add_argument("--file", help="Markdown file (uses # heading as title)")
    ap.add_argument("--status", default="draft", choices=["draft", "publish"])
    ap.add_argument("--cats", help="comma list of category IDs")
    ap.add_argument("--tags", help="comma list of tag IDs")
    args = ap.parse_args()

    cfg = load_config()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            t, b = md_to_title_body(f.read())
        title = args.title or t
        content = args.content or b
    else:
        if not args.title or not args.content:
            sys.exit("Provide --title and --content, or --file")
        title, content = args.title, args.content

    cats = [int(x) for x in args.cats.split(",")] if args.cats else None
    tags = [int(x) for x in args.tags.split(",")] if args.tags else None

    wp_post(cfg, title, content, args.status, cats, tags)


if __name__ == "__main__":
    main()
