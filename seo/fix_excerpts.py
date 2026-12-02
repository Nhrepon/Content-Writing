import json, base64, urllib.request, os
cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wp_config.json")))
site = "https://smartlifehubs.nhrepon.com/"
auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()
def api(path, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(site.rstrip('/') + '/wp-json/wp/v2/' + path.lstrip('/'), data=data, method=method)
    req.add_header('Authorization', 'Basic ' + auth); req.add_header('Content-Type', 'application/json'); req.add_header('User-Agent', 'curl/8.9.1')
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            raw = r.read().decode(); return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        return {"__err__": e.code, "__body__": e.read().decode()[:300]}

updates = {
    11: "Smart Life Hubs is your hands-on guide to fitness gear, smart home tech, and eco-friendly products. Learn how we test, review, and recommend honestly.",
    5719: "These Terms & Conditions govern your use of Smart Life Hubs — covering permitted use, intellectual property, affiliate links, disclaimers, and liability.",
}
for pid, ex in updates.items():
    r = api(f"pages/{pid}", "POST", {"excerpt": ex})
    if isinstance(r, dict) and '__err__' not in r:
        ex_new = r.get('excerpt', {}).get('rendered', '')
        print(f"OK id={pid} new excerpt len={len(ex_new)}")
    else:
        print(f"ERR id={pid}: {r}")
