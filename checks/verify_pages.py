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
        return {"__err__": e.code, "__body__": e.read().decode()[:300]}
    except Exception as e:
        return {"__err__": str(e)}

pages = api("pages?per_page=100&status=publish,draft,pending&context=edit")
print("=== ALL PAGES ===")
for p in pages:
    c = p.get('content', {}).get('rendered', '') or ''
    if '%%MAIL%%' in c:
        mail_flag = '  !!LEFTOVER %%MAIL%%!!'
    else:
        mail_flag = ''
    text = re.sub(r'<[^>]+>', ' ', c); text = re.sub(r'\s+', ' ', text).strip()
    print(f"id={p['id']:>4} status={p['status']:<8} slug={p.get('slug','')!r:<28} words={len(text.split()):<5} excerpt={len(p.get('excerpt',{}).get('rendered','')):>3} chars{mail_flag}")

print("\n=== CHECK NEW PAGES CONTENT (first 300 chars) ===")
for slug in ["terms-and-conditions", "affiliate-disclosure", "disclaimer", "cookie-policy", "about", "privacy-policy"]:
    d = api(f"pages?slug={slug}&context=edit")
    if isinstance(d, list) and d:
        p = d[0]
        c = re.sub(r'<[^>]+>', ' ', p['content']['rendered']); c = re.sub(r'\s+', ' ', c).strip()
        print(f"\n[{slug}] words={len(c.split())}\n  {c[:280]}...")
