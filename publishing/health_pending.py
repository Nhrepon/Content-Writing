import json, glob
slugs = set()
for s in json.load(open('live_all.json')):
    if s.startswith('https://smartlifehubs.com/'):
        slugs.add(s.rstrip('/').split('/')[-1])

# Health section: spec files with category 225 (Health & Sleep) and category 5 (Fitness)
health_pending = []
other_pending = []
for s in sorted(glob.glob('posts/_spec_*.json'), key=lambda p: int(p.split('_')[-1].split('.')[0])):
    d = json.load(open(s))
    slug = d['slug']
    if slug in slugs:
        continue
    if 225 in d['categories']:
        health_pending.append((d['slug'], d['categories'], s))
    elif 5 in d['categories']:
        health_pending.append((d['slug'], d['categories'], s))
    else:
        other_pending.append((d['slug'], d['categories'], s))

print("=== Health-related PENDING spec files ===")
for slug, cats, s in health_pending:
    print(f"{slug[:55]:57s} cats={cats}  [{s}]")

print(f"\nTotal health pending: {len(health_pending)}")
print(f"\n=== Other PENDING spec files (non-health) ===")
for slug, cats, s in other_pending:
    print(f"{slug[:55]:57s} cats={cats}  [{s}]")
