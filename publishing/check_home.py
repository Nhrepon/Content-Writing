import urllib.request, re
url = 'https://smartlifehubs.nhrepon.com/home/'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'})
html = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')
text = re.sub(r'<[^>]+>', ' ', html)
text = re.sub(r'\s+', ' ', text).strip()

print("=== context around 'gun' ===")
for m in re.finditer(r'.{0,140}\bgun\b.{0,140}', text, flags=re.IGNORECASE):
    print("  ...", m.group().strip(), "...")

print("\n=== borderline term counts ===")
for term in ['alcohol', 'beer', 'wine', 'weed', 'cannabis', 'vape', 'cigarette', 'tobacco',
             'prescription', 'medication', 'drug', 'bet', 'casino', 'gambling', 'slot',
             'poker', 'lottery', 'nude', 'naked', 'porn', 'escort', 'hooker']:
    n = len(re.findall(r'\b' + term + r'\b', text, flags=re.IGNORECASE))
    if n:
        print(f"  {term}: {n}")

print("\n=== title / meta desc of homepage ===")
print("  title:", re.search(r'<title>(.*?)</title>', html, re.S).group(1).strip() if re.search(r'<title>(.*?)</title>', html, re.S) else "NONE")
md = re.search(r'<meta[^>]+name="description"[^>]*content="([^"]*)"', html, re.I)
print("  meta desc:", md.group(1) if md else "NONE")