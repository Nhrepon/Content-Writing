import json, base64, urllib.request
cfg = json.load(open('wp_config.json'))
site = 'https://smartlifehubs.nhrepon.com/'
auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()
req = urllib.request.Request(site+'wp-json/wp/v2/users?context=edit&per_page=50', headers={'Authorization':'Basic '+auth,'User-Agent':'curl/8.9.1'})
try:
    d = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
    for u in d:
        print('  user:', u.get('name'), '| email:', u.get('email'), '| slug:', u.get('slug'), '| role:', u.get('roles'))
except Exception as e:
    print('  ERR', e)

# settings
req2 = urllib.request.Request(site+'wp-json/wp/v2/settings', headers={'Authorization':'Basic '+auth,'User-Agent':'curl/8.9.1'})
try:
    s = json.loads(urllib.request.urlopen(req2, timeout=30).read().decode())
    print('\n  site desc:', repr(s.get('description')))
    print('  email:', repr(s.get('email')))
except Exception as e:
    print('  settings ERR', e)
