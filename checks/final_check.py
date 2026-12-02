import json, base64, urllib.request, re, os
cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wp_config.json")))
site = "https://smartlifehubs.nhrepon.com/"
auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()

def api(path):
    req = urllib.request.Request(site.rstrip('/') + '/wp-json/wp/v2/' + path.lstrip('/'), headers={'Authorization': 'Basic ' + auth, 'User-Agent': 'curl/8.9.1'})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return {"__err__": e.code}

pages = api("pages?per_page=100&context=edit")
print("=== FINAL META DESCRIPTIONS ===")
for p in pages:
    ex = p.get('excerpt', {}).get('rendered', '') or ''
    plain = re.sub(r'<[^>]+>', '', ex).replace('&#038;', '&').strip()
    flag = ""
    if len(plain) < 10:
        flag = "  <-- EMPTY"
    elif len(plain) > 160:
        flag = f"  <-- TOO LONG ({len(plain)})"
    print(f"  id={p['id']:>4} {p.get('slug','')!r:<24} len={len(plain):<4} {plain[:110]!r}{flag}")

print("\n=== ROBOTS.TXT (.nhrepon.com) ===")
import urllib.request as u
req = u.Request("https://smartlifehubs.nhrepon.com/robots.txt", headers={'User-Agent': 'curl/8.9.1'})
print(u.urlopen(req, timeout=20).read().decode())

print("\n=== SITEMAP (.nhrepon.com/sitemap.xml/) ===")
req2 = u.Request("https://smartlifehubs.nhrepon.com/sitemap.xml/", headers={'User-Agent': 'Mozilla/5.0'})
sm = u.urlopen(req2, timeout=40).read().decode('utf-8', 'replace')
locs = re.findall(r'<loc>(.*?)</loc>', sm)
print(f"  total URLs: {len(locs)}")
for slug in ['about','privacy-policy','terms-and-conditions','affiliate-disclosure','disclaimer','cookie-policy','contact','blog']:
    found = [l for l in locs if '/' + slug + '/' in l]
    print(f"  {slug}: {'OK' if found else 'MISSING'} {found[0] if found else ''}")
print(f"  home: {'OK' if any(l.endswith('/') and 'smartlifehubs.com/' == l for l in locs) else 'MISSING'}")