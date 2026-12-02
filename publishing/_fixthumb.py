import json, base64, mimetypes, os, sys, urllib.request
import make_thumb
CFG=json.load(open('wp_config.json',encoding='utf-8'))
SITE=CFG['site_url'].rstrip('/')
AUTH='Basic '+base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
spec=json.load(open(sys.argv[1],encoding='utf-8'))
post_id=int(sys.argv[2])
png=f'posts/{spec["slug"]}.png'
make_thumb.render(spec['thumb'] | {'id': spec['thumb'].get('id',900)}, png)
w,h=1280,720
data=open(png,'rb').read()
bnd='----bnd'
body=(f'--{bnd}\r\nContent-Disposition: form-data; name="file"; filename="{os.path.basename(png)}"\r\n'
      f'Content-Type: image/png\r\n\r\n').encode()+data+f'\r\n--{bnd}--\r\n'.encode()
req=urllib.request.Request(SITE+'/wp-json/wp/v2/media',data=body,method='POST',headers={
 'Authorization':AUTH,'User-Agent':'curl/8.9.1','Content-Type':f'multipart/form-data; boundary={bnd}',
 'Content-Disposition':f'attachment; filename="{os.path.basename(png)}"'})
with urllib.request.urlopen(req,timeout=180) as r: m=json.loads(r.read().decode())
print('new media',m['id'],w,h,flush=True)
req2=urllib.request.Request(SITE+f'/wp-json/wp/v2/posts/{post_id}',data=json.dumps({'featured_media':m['id']}).encode(),
 method='POST',headers={'Authorization':AUTH,'User-Agent':'curl/8.9.1','Content-Type':'application/json'})
with urllib.request.urlopen(req2,timeout=120) as r: d=json.loads(r.read().decode())
print('post',post_id,'featured_media',d.get('featured_media'),flush=True)
