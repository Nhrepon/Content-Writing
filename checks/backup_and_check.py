import json, base64, urllib.request, re, os

cfg = json.load(open('wp_config.json'))
site = 'https://smartlifehubs.nhrepon.com/'
auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()

def api(path, method='GET', body=None):
    url = site.rstrip('/') + '/wp-json/wp/v2/' + path.lstrip('/')
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header('Authorization', 'Basic ' + auth)
    req.add_header('Content-Type', 'application/json')
    req.add_header('User-Agent', 'curl/8.9.1')
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw else None), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(), dict(e.headers)
    except Exception as e:
        return None, str(e), {}

# 1) Backup existing pages 2,3,11 (and note 8,13 empty)
for pid in (2, 3, 11):
    st, p, _ = api(f'pages/{pid}?context=edit')
    if st == 200 and isinstance(p, dict):
        content = p.get('content', {}).get('rendered', '') or ''
        with open(f'backup_page_{pid}_{p.get("slug","x")}.html', 'w', encoding='utf-8') as f:
            f.write(content)
        print(f'  backed up page {pid} ({p.get("slug")}): {len(content)} chars -> backup_page_{pid}_{p.get("slug","x")}.html')

# 2) Is 'about' treadmill content duplicated as a post? Search posts for walking pad / treadmill
print('\n--- searching POSTS for treadmill / walking pad / under-desk ---')
for term in ['walking%20pad', 'treadmill', 'under-desk', 'underdesk']:
    st, d, _ = api(f'posts?search={term}&per_page=20&_fields=id,title,slug,status&context=edit')
    if st == 200 and isinstance(d, list):
        for post in d:
            t = (post.get('title', {}).get('rendered') or '')
            sl = post.get('slug', '')
            if 'walking' in sl.lower() or 'treadmill' in sl.lower() or 'under-desk' in sl.lower() or 'under-desk' in t.lower() or 'walking pad' in t.lower():
                print(f'   post id={post["id"]} status={post["status"]} slug={sl!r} title={t!r}')

# 3) Show siteurl/homeurl settings vs what works
print('\n--- WP siteurl/homeurl (canonical) ---')
# There's no direct REST setting for home/siteurl, but check the rendered post link:
st, d, _ = api('posts?per_page=1&status=publish&_fields=link')
if st == 200 and isinstance(d, list) and d:
    print('   example published post link:', d[0].get('link'))
