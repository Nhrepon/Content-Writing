import urllib.request, re
url = 'https://smartlifehubs.nhrepon.com/home/'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'})
html = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')

print("=== does it have <head>? ===")
print("  has <head>:", '<head' in html.lower())
print("  has <html>:", '<html' in html.lower())
print("  has <!DOCTYPE:", html.lower().lstrip().startswith('<!doctype'))
print("  starts with:", repr(html[:80]))
print("  ends with:", repr(html[-200:]))

print("\n=== structure markers ===")
for marker in ['<!--hero-->', '<!--main-->', '<!--content-->', '<!--footer-->', '<!--header-->', '<!--body-->', '<!--section', '<!--form', '<!--nav', '<!--site', '<!--top']:
    print(f"  {marker}: {html.count(marker)}")

print("\n=== search for description / meta in raw ===")
for m in re.finditer(r'(description|og:|twitter:|<title)', html, re.I):
    s = max(0, m.start()-40); e = min(len(html), m.end()+40)
    print("  ...", repr(html[s:e]), "...")

print("\n=== where does the homepage content come from? (search for 'example page' / 'Smart Life Hubs' text) ===")
for term in ['example page', 'Smart Life Hubs', 'hands-on', 'honest reviews']:
    idx = html.lower().find(term.lower())
    print(f"  '{term}': at index {idx}")

print("\n=== total bytes and line count ===")
print("  bytes:", len(html), "lines:", html.count('\n'))