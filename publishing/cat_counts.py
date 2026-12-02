import json, glob
from collections import defaultdict
spec_files = sorted(glob.glob('posts/_spec_*.json'), key=lambda p: int(p.split('_')[-1].split('.')[0]))
cat_counts = defaultdict(list)
for s in spec_files:
    n = int(s.split('_')[-1].split('.')[0])
    d = json.load(open(s))
    cats = tuple(d['categories'])
    cat_counts[cats].append((n, d['slug']))
for cats, items in sorted(cat_counts.items()):
    print(f"Cats {cats}: {len(items)} specs")
    for n, slug in items:
        print(f"   {n}: {slug[:55]}")
