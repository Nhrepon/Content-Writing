#!/usr/bin/env python3
"""Strip trailing FAQPage JSON-LD script from scheduled (status=future) posts.

Theme 'blog-pro' renders FAQ schema automatically from .faq-group/details, so
embedded <script type="application/ld+json">FAQPage... is redundant and shows
as visible text. Removes it from content, keeps status=future/date_gmt/slug/
featured_media untouched, verifies after PUT.

Usage:
  python strip_faq_jsonld.py            # all scheduled posts
  python strip_faq_jsonld.py --id 2596  # single post
"""
import base64, json, os, re, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.dirname(HERE)
CFG = json.load(open(os.path.join(CONTENT, "wp.json"), encoding="utf-8"))[0]
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
HDR = {"Authorization": AUTH, "User-Agent": "curl/8.9.1", "Content-Type": "application/json"}

SCRIPT = re.compile(r'\s*<script type="application/ld\+json">(?=.*?FAQPage).*?</script>\s*(?:</p>)?\s*$', re.S)


def wp(path, method="GET", payload=None):
    req = urllib.request.Request(SITE + path, method=method,
                                 data=json.dumps(payload).encode() if payload else None, headers=HDR)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]


def main():
    ids = []
    for arg in sys.argv[1:]:
        if arg.startswith("--id"):
            ids.append(int(arg.split("=")[1] if "=" in arg else sys.argv[sys.argv.index(arg) + 1]))
    rows = {r["id"]: r for r in json.load(open(os.path.join(HERE, "future_raw.json"), encoding="utf-8"))}
    if ids:
        targets = [rows[i] for i in ids if i in rows]
    else:
        targets = list(rows.values())
    done = skip = fail = 0
    for p in targets:
        rid = p["id"]
        code, v = wp(f"/wp-json/wp/v2/posts/{rid}?context=edit")
        if code != 200:
            print(f"id{rid} GET_FAIL {code}"); fail += 1; continue
        raw = v.get("content", {}).get("raw", "")
        m = SCRIPT.search(raw)
        if not m:
            print(f"id{rid} skip no-faq-script"); skip += 1; continue
        new = raw[:m.start()].rstrip()
        payload = {"content": new, "status": "future", "date_gmt": v["date_gmt"],
                   "slug": v["slug"], "featured_media": v.get("featured_media")}
        code, resp = wp(f"/wp-json/wp/v2/posts/{rid}", method="PUT", payload=payload)
        if code != 200:
            print(f"id{rid} PUT_FAIL {code} {resp}"); fail += 1; continue
        time.sleep(0.4)
        code, v2 = wp(f"/wp-json/wp/v2/posts/{rid}?context=edit")
        ok = (code == 200 and v2.get("status") == "future" and v2.get("date_gmt") == v["date_gmt"]
              and not SCRIPT.search(v2.get("content", {}).get("raw", "")))
        if not ok:
            print(f"id{rid} VERIFY_FAIL status={v2.get('status') if code == 200 else code}"); fail += 1; continue
        print(f"id{rid} ok stripped"); done += 1
    print(f"DONE={done} SKIP={skip} FAIL={fail}")


if __name__ == "__main__":
    main()
