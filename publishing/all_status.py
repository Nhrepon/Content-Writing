import json, glob
slugs = set()
for s in json.load(open('live_all.json')):
    if s.startswith('https://smartlifehubs.com/'):
        slugs.add(s.rstrip('/').split('/')[-1])

print("=== ALL SPEC FILES and status ===")
for s in sorted(glob.glob('posts/_spec_*.json'), key=lambda p: int(p.split('_')[-1].split('.')[0])):
    d = json.load(open(s))
    slug = d['slug']
    status = 'LIVE' if slug in slugs else 'pending'
    print(f"{d['slug'][:55]:57s} {status}")
