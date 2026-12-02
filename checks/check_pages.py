#!/usr/bin/env python3
"""Verify auth + list pages on the correct (live) domain."""
import json, base64, urllib.request, urllib.parse, sys, os

CFG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wp_config.json")
cfg = json.load(open(CFG_PATH))

def api(site, path, method="GET", body=None):
    url = site.rstrip("/") + "/wp-json/wp/v2/" + path.lstrip("/")
    auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Basic " + auth)
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "curl/8.9.1")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw else None), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(), dict(e.headers)
    except Exception as e:
        return None, str(e), {}

site = "https://smartlifehubs.nhrepon.com/"
st, body, hdr = api(site, "users/me?context=edit")
print("AUTH on live domain:", st)
if st == 200:
    print("  user:", body.get("name"), "| roles:", body.get("roles"))

# Pages
st, body, hdr = api(site, "pages?per_page=100&status=publish,draft,pending&context=edit")
pages = body if isinstance(body, list) else []
print("\n--- PAGES (total=", hdr.get("X-WP-Total"), " returned=", len(pages), ") ---")
slugs = set()
for p in pages:
    slugs.add(p.get("slug",""))
    print(f"  id={p['id']:>4} status={p['status']:<8} slug={p.get('slug','')!r:<40} title={p.get('title',{}).get('rendered','')!r}")

essentials = ["home","about","about-us","contact","contact-us","privacy-policy","terms","terms-and-conditions",
              "terms-of-service","affiliate-disclosure","affiliate-disclaimer","disclaimer","cookie-policy"]
print("\n--- ESSENTIAL COVERAGE ---")
for e in essentials:
    print(f"  {'OK ' if e in slugs else 'MISS'} : {e}")

# Also, whats the front page settings
print("\n--- SITE / GEN INFO ---")
for ep in ["settings"]:
    st, body, hdr = api(site, ep)
    if st == 200:
        print("  title:", body.get("title"), "| desc:", (body.get("description") or "")[:80])
        print("  show_on_front:", body.get("show_on_front"), "| page_on_front:", body.get("page_on_front"), "| page_for_posts:", body.get("page_for_posts"))
