import json, base64, urllib.request
cfg = json.load(open('wp_config.json'))
auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()

def api(path):
    req = urllib.request.Request('https://smartlifehubs.nhrepon.com/wp-json/wp/v2/' + path.lstrip('/'),
                                 headers={'Authorization': 'Basic ' + auth, 'User-Agent': 'curl/8.9.1'})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return {"__err__": e.code}

# Full page dump for home, about, a post
for pid, label in [(2, "HOME"), (11, "ABOUT"), (3, "PRIVACY")]:
    p = api("pages/%d?context=edit" % pid)
    if isinstance(p, dict) and '__err__' not in p:
        print("=== %s (id=%d) ===" % (label, pid))
        print("  title:", p.get('title', {}).get('rendered'))
        print("  excerpt:", repr(p.get('excerpt', {}).get('rendered', ''))[:180])
        print("  content chars:", len(p.get('content', {}).get('rendered', '') or ''))
        # Show all top-level keys
        print("  keys:", sorted(p.keys()))
        # Check for meta/plugin-specific fields
        for k in p:
            if 'meta' in k.lower() or 'yoast' in k.lower() or 'rank' in k.lower() or 'seo' in k.lower():
                print("  %s: %s" % (k, repr(p[k])[:200]))
        print()

# Check a post too
posts = api("posts?per_page=1&status=publish&context=edit")
if isinstance(posts, list) and posts:
    p = posts[0]
    print("=== POST (id=%s) ===" % p.get('id'))
    print("  keys:", sorted(p.keys()))
    for k in p:
        if 'meta' in k.lower() or 'yoast' in k.lower() or 'rank' in k.lower() or 'seo' in k.lower():
            print("  %s: %s" % (k, repr(p[k])[:200]))
    print("  excerpt:", repr(p.get('excerpt', {}).get('rendered', ''))[:180])