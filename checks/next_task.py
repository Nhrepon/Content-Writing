#!/usr/bin/env python3
"""Find the next unposted idea.md title (id>=77), build its spec in specs.json if
missing, and print everything the writer needs. Handles a batch count.

Usage:
  python next_task.py          # 1 task (cron path, unchanged behaviour)
  python next_task.py 17       # 17 distinct tasks (ids, e.g. 80-96)
Prints  ... for each task; NO_MORE_TASKS when none remain.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
IDEA = os.path.join(HERE, "idea.md")
SPECS = os.path.join(HERE, "posts", "specs.json")
CMAP = os.path.join(HERE, "posts", "category_map.json")

cat_map = json.load(open(CMAP, encoding="utf-8"))
specs = json.load(open(SPECS, encoding="utf-8"))
spec_ids = {x["id"] for x in specs}

# Arg parsing: optional count N, and optional --min/--max range filter.
N = 1
RMIN, RMAX = 77, 10 ** 9
_pos = []
if len(sys.argv) > 1:
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--min" and i + 1 < len(args):
            RMIN = int(args[i + 1]); i += 2
        elif a == "--max" and i + 1 < len(args):
            RMAX = int(args[i + 1]); i += 2
        elif a.isdigit():
            _pos.append(int(a)); i += 1
        else:
            i += 1
    if _pos:
        N = _pos[0]

STOPWORDS = {"of", "the", "and", "for", "in", "a", "an", "to", "that", "with",
             "vs", "best", "top", "how", "what", "which", "is", "are", "you",
             "your", "2026", "under", "blow", "no", "not", "really", "true"}

# ---- gather unposted ids>=77 (gate on idea.md POSTED marker) ----
tasks = []
for ln in open(IDEA, encoding="utf-8"):
    m = re.match(r"^(\d+)\.\s*\[?([HML])\]?\s*(.+?)\s*(?:<-- POSTED.*)?$", ln)
    if not m:
        continue
    try:
        i = int(m.group(1))
    except ValueError:
        continue
    if RMIN <= i <= RMAX and "<-- POSTED" not in ln:
        tasks.append((i, m.group(3).strip(), m.group(2) if m.group(2) in ("H", "M", "L") else "M"))

if not tasks:
    print("NO_MORE_TASKS")
    sys.exit(0)

tasks.sort()
batch = tasks[:N]


def kw(t):
    t = re.sub(r"\s*\([^)]*\)", "", t)
    t = re.sub(r"(?i)\b(" + "|".join(STOPWORDS) + r")\b", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def slugify(t):
    return re.sub(r"[\s-]+", "-", re.sub(r"[^a-z0-9\s-]", "", t.lower())).strip("-")


issued = []
for id_, title, prio in batch:
    catinfo = next((info for info in cat_map.values() if info["start"] <= id_ <= info["end"]), None)
    if catinfo is None:
        raise SystemExit(f"no category for id {id_}")
    wp_cats = [catinfo["wp_id"]] + catinfo["secondary"]
    base = re.split(r"[:()]", title)[0].strip()
    primary_kw = base.lower()
    slug = slugify(base)
    tag_words = [w for w in kw(base).split() if re.match(r"^[a-z0-9-]+$", w)][:2]
    tags = [primary_kw] + ([w for w in tag_words if w != primary_kw][:1] if tag_words else [])
    spec = {
        "id": id_, "title": title, "slug": slug, "primary_kw": primary_kw,
        "secondary_kws": [], "cats": wp_cats, "tags": tags, "products": [], "faq": [],
        "meta": f"Our 2026 guide to {kw(title).lower() or base.lower()}: the top picks, what to look for, and how to choose the right option for you.",
        "thumb": {
            "badge": catinfo["name"].upper()[:20], "line1": base[:26],
            "highlight": "2026 Guide", "subtitle": "2026 guide · Tested and compared",
            "footer": catinfo["name"],
            "cards": [["⭐", "Top Pick", "Best overall"], ["💰", "Value", "Budget pick"],
                      ["💎", "Premium", "Best quality"], ["✅", "Winner", "Editor pick"]],
        },
    }
    if id_ not in spec_ids:
        specs.append(spec)
        spec_ids.add(id_)
    issued.append((id_, title, prio, spec))

if issued:
    json.dump(specs, open(SPECS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

for id_, title, prio, spec in issued:
    print("TASK id=%d" % id_)
    print("TITLE: %s" % title)
    print("PRIORITY: %s" % prio)
    print("CATEGORY: wp ids %s" % spec["cats"])
    print("SLUG: %s" % spec["slug"])
    print("TAGS: %s" % json.dumps(spec["tags"]))
    print("THUMB: %s" % json.dumps(spec["thumb"], ensure_ascii=False))
    print("ARTICLE_PATH: posts/articles/%d.html" % id_)
    print("---")
