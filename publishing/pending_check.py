import json, glob
slugs = set()
for s in json.load(open('live_all.json')):
    if s.startswith('https://smartlifehubs.com/'):
        slugs.add(s.rstrip('/').split('/')[-1])

pending = []
for s in sorted(glob.glob('posts/_spec_*.json'), key=lambda p: int(p.split('_')[-1].split('.')[0])):
    d = json.load(open(s))
    slug = d['slug']
    if slug not in slugs:
        pending.append((d['slug'], d['categories'], s))
        print(f"{d['slug'][:55]:57s} cats={d['categories']}")

print(f'\nTotal pending spec files: {len(pending)}')
