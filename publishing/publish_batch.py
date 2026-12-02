import base64, json, os, re, sys, urllib.request, urllib.error

HERE = "publishing"
ART = os.path.join(HERE, "articles")
sys.path.insert(0, HERE)
from html_to_blocks import convert

SITE = "https://smartlifehubs.com"
CONFIG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
auth = base64.b64encode(f'{CONFIG["username"]}:{CONFIG["app_password"]}'.encode()).decode()

def api_request(url, data=None, method=None):
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Basic " + auth)
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode())

def post_article(slug, title, gutenberg_html, categories):
    payload = {
        "title": title,
        "content": gutenberg_html,
        "status": "draft",
        "slug": slug,
        "categories": categories,
    }
    url = SITE + "/wp-json/wp/v2/posts"
    data = json.dumps(payload).encode("utf-8")
    out = api_request(url, data)
    print(f"OK  id={out.get('id')} slug={out.get('slug')} status={out.get('status')}")
    return out.get("id")

articles = [
    ("fitbit-air-review.html", "fitbit-air-100-screenless-tracker-that-changes-everything", 5),
    ("fitbit-edge-review.html", "fitbit-edge-google-s-answer-to-apple-watch", 215),
    ("oura-ring-5-review.html", "oura-ring-5-slimmer-tougher-and-still-subscription-locked", 225),
    ("amazfit-balance-3-review.html", "amazfit-balance-3-hyrox-official-wearable-tested", 215),
    ("xiaomi-smart-band-11-review.html", "xiaomi-smart-band-11-21-day-battery-for-under-50", 9),
]

for fname, slug, catid in articles:
    src = os.path.join(ART, fname)
    html = open(src, encoding="utf-8").read()
    html_body = re.sub(r"^<h1>.*?</h1>", "", html, count=1, flags=re.S)
    gutenberg = convert(html_body)
    title = html.split(">", 1)[0].replace("<h1>", "").replace("</h1>", "")
    print(f"--- {fname}: blocks={len(gutenberg)} ---", flush=True)
    post_article(slug, title, gutenberg, [int(catid)])
