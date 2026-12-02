import urllib.request, re
url = 'https://smartlifehubs.nhrepon.com/home/'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'})
html = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')

print("raw len:", len(html))
print("case-insensitive 'gun' in raw:", len(re.findall(r'gun', html, flags=re.I)))
print("case-insensitive 'gun' in stripped text:", len(re.findall(r'\bgun\b', re.sub(r'<[^>]+>', ' ', html), flags=re.I)))

# Show every occurrence with context
for m in re.finditer(r'gun', html, flags=re.IGNORECASE):
    s = max(0, m.start()-100)
    e = min(len(html), m.end()+100)
    print("\n  context:", repr(html[s:e]))

# Also check what the homepage actually contains (featured posts, etc.)
text = re.sub(r'<[^>]+>', ' ', html)
text = re.sub(r'\s+', ' ', text).strip()
print("\n=== homepage visible text (first 600 chars) ===")
print(text[:600])
print("\n=== homepage visible text (last 400 chars) ===")
print(text[-400:])