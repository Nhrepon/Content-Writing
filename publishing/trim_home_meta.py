import json, base64, urllib.request
cfg = json.load(open('wp_config.json'))
site = 'https://smartlifehubs.nhrepon.com/'
auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()
ex = 'Smart Life Hubs: honest reviews and buying guides for fitness gear, smart home tech, and eco-friendly products. Find the best gear for a healthier, smarter home.'
req = urllib.request.Request(site + 'wp-json/wp/v2/pages/2', data=json.dumps({'excerpt': ex}).encode(), method='POST')
req.add_header('Authorization', 'Basic ' + auth)
req.add_header('Content-Type', 'application/json')
req.add_header('User-Agent', 'curl/8.9.1')
r = json.loads(urllib.request.urlopen(req, timeout=40).read().decode())
raw = r['excerpt']['rendered']
plain = raw.replace('<p>', '').replace('</p>', '').replace('&#038;', '&').replace('&#8212;', '—').strip()
print('len=', len(plain), '->', plain)