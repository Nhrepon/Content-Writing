import base64, json, urllib.request, time

site = "https://smartlifehubs.nhrepon.com"
user = "smartLifeExpert"
pw = "BmAe A3Pf eOjx W9kz lfoF wlEZ"
auth = base64.b64encode(f"{user}:{pw}".encode()).decode()

def api(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Basic {auth}", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

out = {}
for page in range(1, 30):
    url = f"{site}/wp-json/wp/v2/posts?per_page=100&page={page}"
    try:
        d = api(url)
    except Exception as e:
        print("page", page, "err", e); break
    n = len(d) if isinstance(d, list) else 0
    print("page", page, "got", n, flush=True)
    if n == 0: break
    for p in d:
        st = p.get("status", "publish")
        out[p["id"]] = {"id": p["id"], "slug": p["slug"], "status": st, "title": p.get("title", {}).get("rendered", "")}
    time.sleep(0.3)

print("TOTAL posts:", len(out))
json.dump(out, open("publishing/all_posts.json", "w"))

from collections import Counter
print("status counts:", Counter(v["status"] for v in out.values()).most_common())
