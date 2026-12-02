#!/usr/bin/env python3
"""Strip years (2023-2027) from all WordPress post slugs to make them evergreen.
Handles collisions by adding an SEO-friendly suffix (-guide, -review, -tips, etc).
Processes both published and future posts.
"""
import base64, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

YEAR_RE = re.compile(r'-?(202[3-7])(-|$)')
CLEAN_RE = re.compile(r'-{2,}')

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
    """Remove year patterns from slug."""
    # Remove "-2026", "-2026-", "2026-" patterns
    s = YEAR_RE.sub(lambda m: '-' if m.group(2) == '-' else '', slug)
    # Collapse multiple dashes
    s = CLEAN_RE.sub('-', s)
    # Strip leading/trailing dashes
    s = s.strip('-')
    return s

def base_slug(slug):
    """Get slug without any numeric suffix for collision checking."""
    return re.sub(r'-\d+$', '', slug)

def find_available_slug(desired_slug, existing_slugs, original_slug):
    """Find an available slug, adding SEO suffixes if needed."""
    if desired_slug not in existing_slugs and desired_slug != original_slug:
        return desired_slug
    # Try SEO-friendly suffixes
    suffixes = ['-guide', '-review', '-tips', '-picks', '-compared', '-tested', '-ranked']
    for suf in suffixes:
        candidate = desired_slug + suf
        if candidate not in existing_slugs:
            return candidate
    # Last resort: add -2 (but user said never generic -2, so we use -guide-2)
    for n in range(2, 20):
        candidate = f"{desired_slug}-guide-{n}"
        if candidate not in existing_slugs:
            return candidate
    return desired_slug  # fallback

def fetch_all_slugs():
    """Fetch all post slugs (published + future) to check collisions."""
    slugs = {}
    for status in ['publish', 'future']:
        page = 1
        while True:
            code, data = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&status={status}&_fields=id,slug&context=edit")
            if code != 200:
                print(f"  ERROR fetching {status} page {page}: {code} {str(data)[:100]}")
                break
            for p in data:
                slugs[p['slug']] = p['id']
            if len(data) < 100:
                break
            page += 1
            time.sleep(0.1)
    return slugs

def fetch_posts_with_years():
    """Fetch all posts that have years in their slug."""
    posts = []
    for status in ['publish', 'future']:
        page = 1
        while True:
            code, data = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&status={status}&_fields=id,slug,title,date_gmt&context=edit")
            if code != 200:
                break
            for p in data:
                if YEAR_RE.search(p['slug']):
                    posts.append(p)
            if len(data) < 100:
                break
            page += 1
            time.sleep(0.1)
    return posts

def main():
    dry = "--dry-run" in sys.argv
    print(f"{'[DRY RUN] ' if dry else ''}Fetching all post slugs for collision check...")
    existing_slugs = fetch_all_slugs()
    print(f"  Total existing slugs: {len(existing_slugs)}")

    print("\nFinding posts with years in slug...")
    posts = fetch_posts_with_years()
    print(f"  Found {len(posts)} posts with years in slug")

    if not posts:
        print("Nothing to fix!")
        return

    # Sort by id (oldest first)
    posts.sort(key=lambda p: p['id'])

    ok = skip = err = 0
    for p in posts:
        pid = p['id']
        old_slug = p['slug']
        new_slug = clean_slug(old_slug)

        if new_slug == old_slug:
            skip += 1
            continue

        # Check collision
        final_slug = find_available_slug(new_slug, existing_slugs, old_slug)

        title = p.get('title', {}).get('rendered', '?')[:50]
        print(f"  id={pid}: '{old_slug}' -> '{final_slug}' | {title}")

        if dry:
            ok += 1
            # Simulate adding to existing for collision purposes
            existing_slugs[final_slug] = pid
            continue

        # Update via REST API
        code, resp = api(f"/wp-json/wp/v2/posts/{pid}", method="PUT", payload={"slug": final_slug})
        if code == 200:
            ok += 1
            existing_slugs[final_slug] = pid
            print(f"    OK")
        else:
            err += 1
            print(f"    ERR {code}: {str(resp)[:100]}")

        time.sleep(0.1)

    print(f"\nDONE ok={ok} skip={skip} err={err}")

if __name__ == "__main__":
    main()
