import urllib.request, re

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, dict(r.headers), r.read().decode('utf-8', 'replace')

st, hdr, html = fetch('https://smartlifehubs.nhrepon.com/home/')
print("=== searching full homepage HTML for head-related markers ===")
for marker in ['<head', '<html', '<!doctype', '<meta', '<title', 'wp_head', 'wp-head', 'get_header', 'charset', 'og:title', 'og:description', 'description']:
    idx = html.lower().find(marker.lower())
    print("  %-18s -> %s" % (marker, "FOUND at %d" % idx if idx >= 0 else "NOT FOUND"))

print("\n=== where does the HTML start and end? ===")
print("  first 100 chars: %r" % html[:100])
print("  last 200 chars: %r" % html[-200:])

print("\n=== does it contain wp_head() output (js, css links)? ===")
for marker in ['<script', '<link', 'wp-content/uploads', 'wp-content/themes', 'wp-includes', 'css', 'js']:
    n = html.lower().count(marker.lower())
    print("  %s: %d occurrences" % (marker, n))

print("\n=== check if there's a <head> anywhere in the full response ===")
print("  '<head' count:", html.lower().count('<head'))
print("  '</head>' count:", html.lower().count('</head>'))
print("  '<body' count:", html.lower().count('<body'))
print("  '</body>' count:", html.lower().count('</body>'))
print("  '<title' count:", html.lower().count('<title'))

print("\n=== look for theme template hints ===")
for m in re.finditer(r'(<!--[^>]{0,80}-->)', html):
    print("  comment: %s" % m.group(0)[:100])