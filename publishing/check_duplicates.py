import json, re

# Load published posts (title + slug + status)
posts = json.load(open("publishing/all_posts.json"))
print("total posts loaded:", len(posts))

# Load potential titles
titles = []
with open("potential-title.md", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        m = re.match(r"^\d{1,3}\.\s+(.+)$", line)
        if m:
            titles.append(m.group(1).strip())

print("potential titles:", len(titles))

def canon(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)   # strip punctuation
    s = re.sub(r"\s+", " ", s).strip()
    return s

pub_canon = {}
for p in posts.values():
    t = p.get("title", "")
    if t:
        pub_canon.setdefault(canon(t), []).append(p)

# Find potential-title titles whose canon matches a published title canon
hits = []
for t in titles:
    c = canon(t)
    if c in pub_canon:
        hits.append((t, pub_canon[c]))

print("TITLE OVERLAPS with published posts:", len(hits))
for t, matches in hits[:40]:
    print("  -", t, "=> id", [m["id"] for m in matches], "[", matches[0]["status"], "]")

ours = [t for t, _ in hits]
print("genuinely novel titles:", len(titles) - len(ours))
