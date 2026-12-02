#!/usr/bin/env python3
"""Find genuine RESOURCE / ROUNDUP pages in the prospect pool, via sitemaps only.

Why: the 27 Sep broken-link pass scanned the pool's HOMEPAGES and write-for-us pages
and got 0 qualified links -- those pages don't cite external resources. Real resource
pages look like "/best-fitness-gadgets/", "/50-essential-home-gym-tools/",
"/top-smart-home-devices/" and DO carry dozens of outbound citations, many of them dead.

Approach (no search engine, matching the existing engine-free house style):
  1. fetch each prospect's sitemap chain: /sitemap.xml -> sitemap_index.xml ->
     sitemap_index{2..5}.xml -> post/page-sitemap*.xml
  2. keep URLs whose slug matches roundup/resource vocabulary AND a niche word
  3. also let the existing prospect `url` field in if it looks like a resource page
  4. write resource_pages.json for broken_link_outreach_v2.py to scan

Read-only. Never sends email.
"""
import concurrent.futures, html, json, os, re, ssl, sys, time
import urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
POOL = os.path.join(HERE, "broken_link_pool.json")
OUT = os.path.join(HERE, "resource_pages.json")
STATE = os.path.join(HERE, "resource_page_state.json")

TIMEOUT = 10
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
CTX = ssl.create_default_context()
MAX_SITEMAPS = 6
MAX_URLS_PER_SITEMAP = 400
MAX_SITES = int(os.environ.get("RP_MAX_SITES", "185"))

# roundup/resource vocabulary -- the page must PROMISE a list of things.
# Built by joining simple alternation lists; kept flat on purpose. An earlier
# grouped version of ROUNDUP/NEGATIVE failed to compile and the traceback was
# unhelpful, so these are now simple enough to eyeball for balance.
_ROUNDUP_WORDS = [
    "best", "top", "greatest", "essential", "must-have", "must", "ultimate", "complete",
    "definitive", "cool", "awesome", "great", "useful", "handy", "powerful", "amazing",
    "resource", "resources", "tools", "toolkit", "gear-guide", "buying-guide",
    "shopping-guide", "checklist", "things", "ideas", "picks", "recommend", "worth-it",
    "roundup", "starter-kit", "gifts-for", "apps-that", "websites-that", "places-to",
    "sites-that",
]
_NICHE_WORDS = [
    "fitness", "workout", "exercise", "gym", "muscle", "weight", "health", "wellness",
    "nutrition", "diet", "sleep", "smart-home", "smart_home", "smarthome", "automation",
    "tech", "gadget", "device", "home", "kitchen", "outdoor", "eco", "treadmill",
    "running", "yoga", "mobility", "recovery", "hydration", "fitness-gadget",
]
_NEG_WORDS = [
    "privacy", "terms", "cookie", "contact", "about", "login", "signin", "sign-up",
    "signup", "register", "account", "category/", "/tag/", "author", "/page/", "feed",
    "sitemap", "comment", "wp-", ".xml", "shop", "cart", "product", "review-of-",
    "/reviews/", "leave-review",
]


def _alt(words):
    return "|".join(re.escape(w) for w in words)


ROUNDUP = re.compile(_alt(_ROUNDUP_WORDS), re.I)
NICHE = re.compile(_alt(_NICHE_WORDS), re.I)
NEGATIVE = re.compile(_alt(_NEG_WORDS), re.I)


def fetch(url, limit=900000):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/xml,text/xml,text/html"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT, context=CTX) as r:
            return r.status, r.geturl(), r.read(limit).decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except Exception:
        return 0, url, ""


def locs(text):
    return [html.unescape(x) for x in re.findall(r"<loc>\s*(https?://[^<\s]+)", text, re.I)]


def classify(url):
    p = urllib.parse.urlsplit(url)
    slug = p.path.lower()
    if NEGATIVE.search(slug):
        return False
    if not ROUNDUP.search(slug.replace(".html", "")):
        return False
    if not NICHE.search(slug):
        return False
    return True


def sitemap_chain(domain):
    """Yield (kind, url, text) through the sitemap hierarchy, conservatively."""
    seen, queue = set(), [f"https://{domain}/sitemap.xml"]
    out = []
    while queue and len(out) < MAX_SITEMAPS:
        u = queue.pop(0)
        if u in seen:
            continue
        seen.add(u)
        st, final, t = fetch(u)
        if st != 200 or not t:
            continue
        low = t.lower()
        if "<sitemapindex" in low or "<loc>" in low and "<?xml" in low and "<urlset" not in low:
            kids = locs(t)
            # index -> take a bounded, ordered slice of likely page/post sitemaps
            for k in kids:
                if re.search(r"(page|post|article|blog|content)", k, re.I) and k not in seen:
                    queue.append(k)
                elif len(seen) < MAX_SITEMAPS and k not in seen:
                    queue.append(k)
        if "<urlset" in low:
            out.append((u, t))
    return out


def scan_domain(domain, extra_url=""):
    found, requests = [], 0
    if extra_url and classify(extra_url):
        found.append(extra_url)
    for su, text in sitemap_chain(domain):
        requests += 1
        for u in locs(text)[:MAX_URLS_PER_SITEMAP]:
            if classify(u):
                found.append(u)
    return domain, list(dict.fromkeys(found)), requests


def main():
    pool = json.load(open(POOL, encoding="utf-8"))
    state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    todo = [p for p in pool if p["domain"] not in state]
    print("scanning", len(todo), "of", len(pool), "sites for resource pages", flush=True)

    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(scan_domain, p["domain"], p.get("url", "")): p["domain"] for p in todo}
        for i, f in enumerate(concurrent.futures.as_completed(futs), 1):
            try:
                d, urls, _ = f.result()
                results[d] = urls
                state[d] = {"count": len(urls), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            except Exception as e:
                state[futs[f]] = {"count": 0, "error": type(e).__name__}
            if i % 30 == 0:
                print("  scanned", i, "| sites with resource pages:",
                      sum(1 for v in results.values() if v), flush=True)

    json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    pages = {d: u for d, u in results.items() if u}
    json.dump(pages, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    total = sum(len(v) for v in pages.values())
    print()
    print("sites scanned:", len(state))
    print("sites WITH resource pages:", len(pages))
    print("total resource pages found:", total)
    for d, u in sorted(pages.items(), key=lambda t: -len(t[1]))[:15]:
        print("  %-28s %d pages  e.g. %s" % (d, len(u), u[0][:70]))


if __name__ == "__main__":
    main()
