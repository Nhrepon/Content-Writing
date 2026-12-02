import json, base64, urllib.request, os
cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wp_config.json")))
site = "https://smartlifehubs.nhrepon.com/"
auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()

def api(path, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(site.rstrip('/') + '/wp-json/wp/v2/' + path.lstrip('/'), data=data, method=method)
    req.add_header('Authorization', 'Basic ' + auth)
    req.add_header('Content-Type', 'application/json')
    req.add_header('User-Agent', 'curl/8.9.1')
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            raw = r.read().decode()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        return {"__err__": e.code, "__body__": e.read().decode()[:300]}

updates = {
    2: "Smart Life Hubs — honest, hands-on reviews and buying guides for fitness gear, smart home tech, and eco-friendly products. Find the best gear for a healthier, smarter home.",
    13: "Contact Smart Life Hubs for product review requests, corrections, or questions. Reach our team directly.",
    8: "Smart Life Hubs blog — deep reviews and buying guides for fitness gear, smart home tech, and eco-friendly products.",
}

for pid, ex in updates.items():
    r = api(f"pages/{pid}", "POST", {"excerpt": ex})
    if isinstance(r, dict) and '__err__' not in r:
        ex_new = r.get('excerpt', {}).get('rendered', '')
        plain = ex_new.replace('<p>','').replace('</p>','').replace('&#038;','&').strip()
        print(f"OK id={pid} len={len(plain)} -> {plain[:100]}")
    else:
        print(f"ERR id={pid}: {r}")