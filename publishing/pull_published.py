import base64, json, urllib.request, time

site = "https://smartlifehubs.nhrepon.com"
user = "smartLifeExpert"
pw = "BmAe A3Pf eOjx W9kz lfoF wlEZ"
auth = base64.b64encode(f"{user}:{pw}".encode()).decode()

def api(url):
    req = urllib.request.Request(url, headers={
        "Authorization": f"Basic {auth}",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode())

def get_all(path):
    out = []
    page = 1
    while True:
        url = f"{site}{path}&per_page=100&page={page}"
        d = api(url)
        if not isinstance(d, list) or len(d) == 0:
            break
        out.extend(d)
        page += 1
        time.sleep(0.4)
    return out

# Published
posts = get_all("/wp-json/wp/v2/posts?status=publish")
print("PUBLISHED:", len(posts))
json.dump([p["slug"] for p in posts], open("/c/Users/NHRepon/Desktop/content/publishing/published_slugs.json", "w"))

# Drafts
drafts = get_all("/wp-json/wp/v2/posts?status=draft")
print("DRAFTS:", len(drafts))
json.dump([p["slug"] for p in drafts], open("/c/Users/NHRepon/Desktop/content/publishing/draft_slugs.json", "w"))

ids = sorted(p["id"] for p in posts)
print("published id range:", ids[0], "-", ids[-1] if ids else None)

# Categories
cats = {}
for p in posts:
    for cid in (p.get("categories") or []):
        cats[cid] = cats.get(cid, 0) + 1
print("top categories:", sorted(cats.items(), key=lambda x: -x[1])[:12])
