import urllib.request, re
url = 'https://smartlifehubs.nhrepon.com/home/'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'})
html = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')

print("=== ALL meta tags (raw search, whole HTML) ===")
for m in re.finditer(r'<meta[^>]*>', html, re.I):
    print("  ", m.group())

print("\n=== <title> tag ===")
t = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
print("  ", t.group(1).strip() if t else "NONE")

print("\n=== plugins ===")
for m in set(re.findall(r'wp-content/plugins/[a-zA-Z0-9_-]+', html, re.I)):
    print("  ", m)

print("\n=== first 600 chars of raw HTML ===")
print(repr(html[:600]))