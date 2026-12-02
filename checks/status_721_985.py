#!/usr/bin/env python3
import json,urllib.request,urllib.parse,base64,re
from concurrent.futures import ThreadPoolExecutor, as_completed
CFG=json.load(open('wp_config.json')); SITE=CFG['site_url'].rstrip('/')
AUTH='Basic '+base64.b64encode(f"{CFG['username']}:{CFG['app_password']}".encode()).decode()
SPECS=json.load(open('posts/specs.json'))
def slugify(t):
    t=t.lower().strip(); t=re.sub(r'[^a-z0-9\s-]','',t); return re.sub(r'[\s-]+','-',t).strip('-')
specs=[s for s in SPECS if 721<=s['id']<=985]
def chk(s):
    sl=slugify(s['title'])
    req=urllib.request.Request(SITE+f'/wp-json/wp/v2/posts?slug={urllib.parse.quote(sl)}&status=draft,publish,pending')
    req.add_header('Authorization',AUTH)
    try:
        with urllib.request.urlopen(req,timeout=30) as r: d=json.loads(r.read())
        if not d: return (s['id'],'MISSING')
        return (s['id'], d[0].get('status'))
    except Exception as e:
        return (s['id'],'ERR:'+str(e)[:60])
counts={}
res=[]
with ThreadPoolExecutor(max_workers=16) as ex:
    for r in as_completed([ex.submit(chk,s) for s in specs]):
        i,st=r.result(); res.append((i,st)); counts[st]=counts.get(st,0)+1
print('COUNTS:',counts)
missing=[i for i,st in res if st=='MISSING']
err=[(i,st) for i,st in res if str(st).startswith('ERR')]
if missing: print('MISSING_IDS='+','.join(map(str,sorted(missing))))
if err: print('ERR='+','.join(f'{i}:{st}' for i,st in err[:10]))
