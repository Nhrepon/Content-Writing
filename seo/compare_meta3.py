import urllib.request, re, json, base64

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, dict(r.headers), r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode('utf-8', 'replace')

# Fetch a real post via .nhrepon.com path
for label, url in [
    ("HOME", "https://smartlifehubs.nhrepon.com/home/"),
    ("ABOUT", "https://smartlifehubs.nhrepon.com/about/"),
    ("POST-1", "https://smartlifehubs.nhrepon.com/blog/best-unusual-gadgets-of-2026-weird-tech-worth-buying/"),
    ("POST-2", "https://smartlifehubs.nhrepon.com/blog/amazon-prime-day-vs-black-friday-deals-of-2026-when-prices-drop-lowest/"),
]:
    st, hdr, html = fetch(url)
    has_head = '<head' in html.lower()
    has_title = '<title' in html.lower()
    has_desc = 'name="description"' in html.lower()
    title_tag = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    desc_tag = re.search(r'<meta[^>]*name="description"[^>]*>', html, re.I)
    print("%s: http=%s bytes=%d has<head>=%s has<title>=%s has<meta desc>=%s" % (label, st, len(html), has_head, has_title, has_desc))
    print("    title: %s" % (title_tag.group(1).strip()[:120] if title_tag else "NONE"))
    print("    meta desc: %s" % (desc_tag.group(0)[:150] if desc_tag else "NONE"))
    print("    first 70 chars: %r" % html[:70])
    print()