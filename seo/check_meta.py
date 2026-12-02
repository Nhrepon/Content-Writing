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
print("=== META DESCRIPTIONS (excerpt) ===")
for p in pages:
    ex = p.get('excerpt', {}).get('rendered', '') or ''
    plain = re.sub(r'<[^>]+>', '', ex).strip()
    flag = ""
    if len(plain) < 10:
        flag = "  <-- EMPTY / TOO SHORT"
    elif len(plain) > 160:
        flag = "  <-- TOO LONG (>160)"
    if "example" in plain.lower() or "sample" in plain.lower():
        flag += "  <-- DEFAULT TEMPLATE TEXT"
    print(f"  id={p['id']:>4} {p.get('slug','')!r:<24} len={len(plain):<4} {plain[:110]!r}{flag}")

# Check blog page specifically
print("\n=== BLOG PAGE (id=8) ===")
b = api("pages/8?context=edit")
if isinstance(b, dict) and '__err__' not in b:
    print("  title:", b.get('title',{}).get('rendered'))
    print("  excerpt:", repr(b.get('excerpt',{}).get('rendered',''))[:150])
    print("  content chars:", len(b.get('content',{}).get('raw','') or ''))