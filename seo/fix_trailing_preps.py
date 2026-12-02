#!/usr/bin/env python3
"""Strip dangling trailing prepositions from all WordPress post slugs."""
import base64, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

TRAILING_PREPS = {
    'of', 'in', 'for', 'at', 'to', 'on', 'by', 'with', 'from', 'up', 'out',
    'about', 'into', 'over', 'under', 'after', 'before', 'since', 'until',
    'through', 'during', 'without', 'between', 'against', 'along', 'around',
    'beyond', 'across', 'toward', 'towards', 'upon', 'among', 'within'
}

def api(path, method="GET", payload=None, timeout=60, retries=3):
    body = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(SITE + path, data=body, method=method,
                                 headers={"Authorization": AUTH, "User-Agent": "curl/8.9.1"})
    if payload is not None:
        req.add_header("Content-Type", "application/json")
    for i in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < retries - 1:
                time.sleep(6); continue
            return e.code, e.read().decode("utf-8", "replace")[:300]
        except Exception as e:
            if i < retries - 1:
                time.sleep(3); continue
            return 500, str(e)
    return 500, "max retries"

def clean_slug(slug):
    """Remove trailing preposition if it's meaningful."""
    parts = slug.split('-')
    if len(parts) >= 2 and parts[-1].lower() in TRAILING_PREPS:
        return '-'.join(parts[:-1])
    return slug

def fetch_all_slugs():
    """Fetch all post slugs for collision checking."""
    slugs = {}
    for status in ['publish', 'future']:
        page = 1
        while True:
            code, data = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&status={status}&_fields=id,slug&context=edit")
            if code != 200:
                break
            for p in data:
                slugs[p['slug']] = p['id']
            if len(data) < 100:
                break
            page += 1
            time.sleep(0.1)
    return slugs

def fetch_posts_with_trailing_prep():
    """Fetch posts ending with a preposition."""
    posts = []
    for status in ['publish', 'future']:
        page = 1
        while True:
            code, data = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&status={status}&_fields=id,slug,title&context=edit")
            if code != 200:
                break
            for p in data:
                if p['slug'].split('-')[-1].lower() in TRAILING_PREPS:
                    posts.append(p)
            if len(data) < 100:
                break
            page += 1
            time.sleep(0.1)
    return posts

def find_available_slug(desired, existing):
    if desired not in existing:
        return desired
    for suf in ['-guide', '-review', '-tips', '-picks', '-1', '-2']:
        if desired + suf not in existing:
            return desired + suf
    return desired

def main():
    dry = "--dry-run" in sys.argv
    print(f"{'[DRY RUN] ' if dry else ''}Fetching slugs...")
    existing = fetch_all_slugs()
    print(f"  Total existing slugs: {len(existing)}")

    posts = fetch_posts_with_trailing_prep()
    print(f"  Found {len(posts)} posts with trailing preposition")

    if not posts:
        print("Nothing to fix!")
        return

    posts.sort(key=lambda p: p['id'])
    ok = skip = err = 0
    for p in posts:
        pid = p['id']
        old = p['slug']
        new = clean_slug(old)
        if new == old:
            skip += 1
            continue

        final = find_available_slug(new, existing)
        title = p.get('title', {}).get('rendered', '?')[:45]
        print(f"  id={pid}: '{old}' -> '{final}' | {title}")

        if not dry:
            code, resp = api(f"/wp-json/wp/v2/posts/{pid}", method="PUT", payload={"slug": final})
            if code == 200:
                ok += 1
                existing[final] = pid
            else:
                err += 1
                print(f"    ERR {code}: {str(resp)[:80]}")
        else:
            ok += 1
            existing[final] = pid

        time.sleep(0.08)

    print(f"\nDONE ok={ok} skip={skip} err={err}")

if __name__ == "__main__":
    main()
