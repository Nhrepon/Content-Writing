import urllib.request, re
url = 'https://smartlifehubs.nhrepon.com/home/'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'})
html = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')

print("=== ALL <meta> tags in <head> ===")
head = re.search(r'<head>(.*?)</head>', html, re.S)
head_html = head.group(1) if head else html
for m in re.finditer(r'<meta[^>]*>', head_html, re.I):
    print("  ", m.group())

print("\n=== SEO plugin markers in <head> ===")
for marker in ['yoast', 'rank_math', 'rank-math', 'all in one seo', 'aioseo', 'wpseo', 'squirrly', 'seo by squirrly']:
    if marker.lower() in head_html.lower():
        print(f"  FOUND: {marker}")

print("\n=== <title> tag ===")
t = re.search(r'<title>(.*?)</title>', html, re.S)
print("  ", t.group(1).strip() if t else "NONE")

print("\n=== theme / template detection ===")
for m in re.finditer(r'theme-[a-z0-9-]+', html, re.I):
    print("  ", m.group())
for m in re.finditer(r'wp-content/themes/[a-zA-Z0-9_-]+', html, re.I):
    print("  ", m.group())
for m in re.finditer(r'wp-content/plugins/[a-zA-Z0-9_-]+', html, re.I):
    print("  ", m.group())

print("\n=== og:title / og:url ===")
for m in re.finditer(r'<meta[^>]*property="og:[^"]*"[^>]*>', html, re.I):
    print("  ", m.group())