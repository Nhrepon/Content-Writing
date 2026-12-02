import json, re

# Published slugs (from live site)
pub = set(json.load(open("publishing/published_slugs.json")))
print("published slugs:", len(pub))
print("published sample:", sorted(pub)[:5])

# Article files
import os
art = "publishing/articles"
files = sorted(os.listdir(art))
print("\narticle files:", files)

def evergreen_slug(title):
    s = title.lower()
    # strip year
    s = re.sub(r"\b(2026|2027|2025)\b", "", s)
    # strip the leading rank-like word and "review" etc
    s = re.sub(r"\b(10|best|top|review|the|of|at|a|an)\b", " ", s, flags=re.I)
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s

# Titles from the 5 files (first line = h1)
titles = {}
for f in files:
    if f.endswith(".html"):
        t = open(os.path.join(art, f), encoding="utf-8").read().splitlines()[0].replace("<h1>", "").replace("</h1>", "")
        titles[f] = t

print("\n--- duplicate check ---")
for f, t in titles.items():
    slug = evergreen_slug(t)
    # find published posts with similar slug
    similar = [s for s in pub if slug in s or s in slug]
    fuller = [s for s in pub if s.startswith(slug[:40]) or slug.startswith(s[:40])]
    hit = slug in pub
    print(f"{f}: title='{t}'")
    print(f"   slug='{slug}'  in_published={hit}  similar={similar[:3]}")
