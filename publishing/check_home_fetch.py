import urllib.request, re, time

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, dict(r.headers), r.read().decode('utf-8', 'replace')

# Fetch homepage multiple times to check consistency
for i in range(3):
    st, hdr, html = fetch('https://smartlifehubs.nhrepon.com/home/')
    has_head = '<head' in html.lower()
    has_title = '<title' in html.lower()
    has_desc = 'name="description"' in html.lower()
    print("fetch %d: http=%s bytes=%d has<head>=%s has<title>=%s has<meta desc>=%s" % (i, st, len(html), has_head, has_title, has_desc))

# Check response headers / cache
st, hdr, html = fetch('https://smartlifehubs.nhrepon.com/home/')
print("\n=== response headers ===")
for k, v in hdr.items():
    print("  %s: %s" % (k, v))

# Compare with a post page (known to have head)
st2, hdr2, html2 = fetch('https://smartlifehubs.nhrepon.com/blog/best-yoga-mats-of-2026-thick-non-slip-and-eco-friendly-ones/')
print("\n=== post page: http=%s bytes=%d has<head>=%s has<title>=%s has<meta desc>=%s" % (st2, len(html2), '<head' in html2.lower(), '<title' in html2.lower(), 'name="description"' in html2.lower()))

# Compare with about page
st3, hdr3, html3 = fetch('https://smartlifehubs.nhrepon.com/about/')
print("\n=== about page: http=%s bytes=%d has<head>=%s has<title>=%s has<meta desc>=%s" % (st3, len(html3), '<head' in html3.lower(), '<title' in html3.lower(), 'name="description"' in html3.lower()))

# Show the very end of homepage HTML (where head should be)
print("\n=== homepage: first 120 chars ===")
print(repr(html[:120]))
print("\n=== homepage: chars 100-260 ===")
print(repr(html[100:260]))