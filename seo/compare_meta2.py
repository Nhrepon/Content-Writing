import urllib.request, re, json, base64

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, dict(r.headers), r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode('utf-8', 'replace')

cfg = json.load(open('wp_config.json'))
auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()
req = urllib.request.Request('https://smartlifehubs.nhrepon.com/wp-json/wp/v2/posts?per_page=3&status=publish&_fields=link,title&context=edit',
                             headers={'Authorization': 'Basic ' + auth, 'User-Agent': 'curl/8.9.1'})
posts = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
print("posts returned:", len(posts))
for p in posts:
    print("  id=%s slug=%s link=%s" % (p.get('id'), p.get('slug'), p.get('link')))

# Fetch a real post
link = posts[0].get('link')
print("\n=== fetching POST:", link)
st, hdr, html = fetch(link)
has_head = '<head' in html.lower()
has_title = '<title' in html.lower()
has_desc = 'name="description"' in html.lower()
print("http=%s bytes=%d has<head>=%s has<title>=%s has<meta desc>=%s" % (st, len(html), has_head, has_title, has_desc))
title_tag = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
desc_tag = re.search(r'<meta[^>]*name="description"[^>]*>', html, re.I)
print("title tag: %s" % (title_tag.group(0)[:150] if title_tag else "NONE"))
print("meta desc: %s" % (desc_tag.group(0)[:150] if desc_tag else "NONE"))
print("first 80 chars: %r" % html[:80])

# Also check the sitemap's homepage URL
print("\n=== sitemap homepage entry ===")
req2 = urllib.request.Request('https://smartlifehubs.nhrepon.com/sitemap.xml/', headers={'User-Agent': 'Mozilla/5.0'})
sm = urllib.request.urlopen(req2, timeout=40).read().decode('utf-8', 'replace')
for m in re.finditer(r'<url>(.*?)</url>', sm, re.S):
    url_block = m.group(1)
    loc = re.search(r'<loc>(.*?)</loc>', url_block)
    if loc and loc.group(1).rstrip('/') == 'https://smartlifehubs.com':
        print("  found homepage sitemap entry:")
        print(url_block[:400])
        break