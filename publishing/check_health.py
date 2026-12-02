import json, glob
slugs = set()
for s in json.load(open('live_all.json')):
    if s.startswith('https://smartlifehubs.com/'):
        slugs.add(s.rstrip('/').split('/')[-1])
pending = []
for s in sorted(glob.glob('posts/_spec_*.json'), key=lambda p: int(p.split('_')[-1].split('.')[0])):
    d = json.load(open(s))
    cats = d['categories']
    if 225 in cats or (len(cats) > 1 and 225 in cats):
        slug = d['slug']
        status = 'LIVE' if slug in slugs else 'pending'
        if status == 'pending':
            pending.append((d['slug'], cats))
        print(f"{slug[:52]:54s} {'LIVE' if status=='LIVE' else 'pending'}")
print('--- pending Health spec slugs count:', len(pending))
