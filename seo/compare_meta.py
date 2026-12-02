import urllib.request, re

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, dict(r.headers), r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode('utf-8', 'replace')

# Compare homepage vs about vs a real post
for label, url in [
    ("HOME", "https://smartlifehubs.nhrepon.com/home/"),
    ("ABOUT", "https://smartlifehubs.nhrepon.com/about/"),
    ("PRIVACY", "https://smartlifehubs.nhrepon.com/privacy-policy/"),
]:
    st, hdr, html = fetch(url)
    has_head = '<head' in html.lower()
    has_title = '<title' in html.lower()
    has_desc = 'name="description"' in html.lower()
    title_tag = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    desc_tag = re.search(r'<meta[^>]*name="description"[^>]*>', html, re.I)
    print("%s: http=%s bytes=%d has<head>=%s has<title>=%s has<meta desc>=%s" % (label, st, len(html), has_head, has_title, has_desc))
    print("    title tag: %s" % (title_tag.group(0)[:120] if title_tag else "NONE"))
    print("    meta desc: %s" % (desc_tag.group(0)[:120] if desc_tag else "NONE"))
    print("    first 60 chars: %r" % html[:60])
    print()

# Find a working post URL from the sitemap
import json, base64
cfg = json.load(open('wp_config.json'))
auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()
req = urllib.request.Request('https://smartlifehubs.nhrepon.com/wp-json/wp/v2/posts?per_page=3&status=publish&_fields=link,title&context=edit',
                             headers={'Authorization': 'Basic ' + auth, 'User-Agent': 'curl/8.9.1'})
posts = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
for p in posts:
    print("POST: id=%s slug=%s link=%s" % (p['id'], p.get('slug'), p.get('link')))
    st, hdr, html = fetch(p['link'])
    has_head = '<head' in html.lower()
    has_title = '<title' in html.lower()
    has_desc = 'name="description"' in html.lower()
    title_tag = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    desc_tag = re.search(r'<meta[^>]*name="description"[^>]*>', html, re.I)
    print("    http=%s bytes=%d has<head>=%s has<title>=%s has<meta desc>=%s" % (st, len(html), has_head, has_title, has_desc))
    print("    title tag: %s" % (title_tag.group(0)[:120] if title_tag else "NONE"))
    print("    meta desc: %s" % (desc_tag.group(0)[:120] if desc_tag else "NONE"))
    print()