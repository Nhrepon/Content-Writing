#!/usr/bin/env python3
"""Fix duplicate FAQ blocks - some posts have bp-faq section duplicated."""
import base64, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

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

def clean_content(content, pid):
    """Clean duplicate bp-faq sections. Returns (was_modified, new_content)."""
    original = content
    
    # Find all bp-faq sections
    bp_matches = list(re.finditer(r'<section[^>]*class="[^"]*bp-faq[^"]*"[^>]*>.*?</section>', content, re.S))
    
    if len(bp_matches) > 1:
        # Keep the LAST one, remove earlier ones
        # But also check if the earlier one is inside a different structure
        last = bp_matches[-1]
        for m in bp_matches[:-1]:
            content = content[:m.start()] + content[m.end():]
    
    # Also handle case where there are duplicate bp-faq h2 IDs
    # Find all h2#bp-faq
    bp_h2s = list(re.finditer(r'<h2[^>]*id="bp-faq"[^>]*>.*?</h2>', content))
    if len(bp_h2s) > 1:
        # Keep the last one
        for m in bp_h2s[:-1]:
            content = content[:m.start()] + content[m.end():]
    
    was_modified = (content != original)
    return was_modified, content

def main():
    dry = "--dry-run" in sys.argv
    
    print(f"{'[DRY RUN] ' if dry else ''}Scanning for duplicate bp-faq sections...")
    
    posts_to_fix = []
    total = 0
    
    for status in ['publish', 'future']:
        page = 1
        while True:
            code, data = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&status={status}&_fields=id,slug,content&context=edit")
            if code != 200:
                print(f"  ERROR fetching {status} page {page}: {code}")
                break
            for p in data:
                total += 1
                content = p.get('content', {}).get('rendered', '')
                modified, new_content = clean_content(content, p['id'])
                if modified:
                    posts_to_fix.append({
                        'id': p['id'],
                        'slug': p['slug'],
                        'status': status,
                        'old_len': len(content),
                        'new_len': len(new_content),
                        'new_content': new_content,
                    })
            if len(data) < 100:
                break
            page += 1
    
    print(f"  Total posts: {total}")
    print(f"  Posts with duplicate bp-faq: {len(posts_to_fix)}")
    
    if not posts_to_fix:
        print("Nothing to fix!")
        return
    
    print(f"\nSamples:")
    for p in posts_to_fix[:10]:
        print(f"  id={p['id']:>4} [{p['status']:<7}] {p['slug'][:50]:<50} {p['old_len']} -> {p['new_len']} chars")
    
    if dry:
        print(f"\n[DRY RUN] Would update {len(posts_to_fix)} posts")
        return
    
    ok = err = 0
    for p in posts_to_fix:
        code, resp = api(f"/wp-json/wp/v2/posts/{p['id']}", method="PUT", payload={"content": p['new_content']})
        if code == 200:
            ok += 1
        else:
            err += 1
            print(f"  ERR id={p['id']}: {code} {str(resp)[:80]}")
        time.sleep(0.08)
    
    print(f"\nDONE ok={ok} err={err}")

if __name__ == "__main__":
    main()
