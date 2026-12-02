#!/usr/bin/env python3
"""
Niche listicle harvester — search-engine free.

Guest-post directory sites (blogheist, miska, writeforustechnology, seosandwitch)
publish dozens of niche listicles ("fitness and exercise guest posting sites",
"pet blogs that accept guest posts"...). Each links to real outreach targets.

Works entirely via sitemaps + page fetches, so it runs while DDG is blocked.

    python listicle_harvest.py discover   -> list niche listicles from sitemaps
    python listicle_harvest.py harvest    -> fetch listicles, merge prospects
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse

HERE = "C:/Users/NHRepon/Desktop/content"
STATE = HERE + "/prospects_state.json"

sys.path.insert(0, HERE)
import importlib.util

_spec = importlib.util.spec_from_file_location("pf", HERE + "/prospect_finder.py")
pf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pf)

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# Listicle sites whose sitemaps we crawl.
SITES = ["blogheist.com", "miska.co.in", "writeforustechnology.com",
         "seosandwitch.com"]

# Only keep listicles matching SmartLifeHubs niches.
NICHE_WORDS = [
    "fitness", "health", "exercise", "workout", "weight", "wellness",
    "nutrition", "diet", "beauty", "skincare", "hair", "sleep",
    "pet", "dog", "cat", "animal", "technology", "tech", "gadget",
    "smart-home", "smarthome", "home-improvement", "kitchen", "home",
    "garden", "eco", "green", "sustainab", "cycling", "bike", "travel",
    "parenting", "baby", "senior", "aging", "laptop", "computing",
    "phone", "tablet", "wearable", "security", "massage", "recovery",
    "office", "ergonom", "coffee", "food", "lifestyle", "consumer",
]
# Never harvest these off-niche listicles.
SKIP_WORDS = ["casino", "crypto", "blockchain", "igaming", "gambl", "adult",
              "polit", "law", "franchise", "luxury", "saas", "crm", "seo-",
              "web3", "fashion-", "realestate", "real-estate", "finance",
              "automotive", "forex", "trading", "law-", "lawyer", "politic"]

LISTICLE_HINTS = ("guest-post", "guest_post", "guestpost", "guest-blogging",
                  "guest-posting", "write-for-us", "writeforus", "write_for_us")

# A link counts as a prospect if it looks like a guest-post landing page.
PATH_HINTS = ("write-for-us", "write_for_us", "writeforus", "guest-post",
              "guest_post", "guestpost", "submit-a-guest", "submit-guest",
              "submit-an-article", "contribute", "guest-author",
              "submit-post", "write-for")
ANCHOR_HINTS = ("write for us", "guest post", "submit a guest post",
                "contribute", "submit an article", "guest article",
                "write-for-us", "writeforus", "submit a post")


def curl(url, timeout=20):
    return subprocess.run(["curl", "-s", "-m", str(timeout), "-L", "-A", UA,
                           url], capture_output=True, text=True,
                          timeout=timeout + 10).stdout


def site_sitemap_urls(site):
    """All post/page sitemap URLs for a WordPress-ish site."""
    hosts = [f"https://{site}", f"https://www.{site}"]
    idx_names = ["sitemap.xml", "sitemap_index.xml", "wp-sitemap.xml",
                 "sitemap-index.xml"]
    urls = set()
    for host in hosts:
        for name in idx_names:
            doc = curl(f"{host}/{name}")
            found = [u.strip() for u in re.findall(r"<loc>(.*?)</loc>", doc, re.S)]
            if found:
                for u in found:
                    if re.search(r"(post|page)-sitemap\d*\.xml", u):
                        urls.add(u)
                break
    return sorted(urls)


def discover():
    out = {}
    for site in SITES:
        sm = site_sitemap_urls(site)
        hits = []
        for u in sm:
            doc = curl(u)
            posts = [p.strip() for p in re.findall(r"<loc>(.*?)</loc>", doc, re.S)]
            for p in posts:
                low = p.lower()
                if not any(h in low for h in LISTICLE_HINTS):
                    continue
                if any(s in low for s in SKIP_WORDS):
                    continue
                if any(n in low for n in NICHE_WORDS):
                    hits.append(p)
        out[site] = sorted(set(hits))
        print(f"{site}: {len(sm)} sitemaps -> {len(out[site])} niche listicles",
              flush=True)
    json.dump(out, open(HERE + "/listicles.json", "w", encoding="utf-8"),
              indent=1)
    total = sum(len(v) for v in out.values())
    print(f"\n{total} niche listicles -> {HERE}/listicles.json")
    return out


def harvest():
    try:
        lists = json.load(open(HERE + "/listicles.json", encoding="utf-8"))
    except FileNotFoundError:
        lists = discover()
    state = json.load(open(HERE + "/prospects_state.json", encoding="utf-8"))
    before = len(state["candidates"])
    seen_urls = set()
    total_new = 0
    n_lists = sum(len(v) for v in lists.values())
    i = 0
    for site, urls in lists.items():
        for list_url in urls:
            i += 1
            print(f"[{i}/{n_lists}] {list_url}", flush=True)
            try:
                html = pf.get(list_url, timeout=25)
            except Exception as exc:
                print(f"    x {type(exc).__name__}", flush=True)
                time.sleep(1.0)
                continue
            found = 0
            for m in re.finditer(r'<a([^>]*?)href="(https?://[^"]+)"([^>]*)>'
                                 r'(.*?)</a>', html, re.S | re.I):
                href = m.group(2)
                text = re.sub(r"\s+", " ",
                              pf.TAG_RE.sub("", m.group(4))).strip()
                dom = pf.root_domain(href)
                if (not dom or dom in pf.BLOCKED or dom in seen_urls
                        or dom in state["candidates"] or dom in SITES):
                    continue
                path = urllib.parse.urlparse(href).path.lower()
                if any(h in path for h in PATH_HINTS) or \
                   any(h in text.lower() for h in ANCHOR_HINTS):
                    seen_urls.add(dom)
                    state["candidates"][dom] = {
                        "domain": dom, "url": href, "title": text[:140],
                        "query": "listicle:" + site, "verified": None,
                    }
                    found += 1
                    total_new += 1
            print(f"    +{found} prospects", flush=True)
            if i % 10 == 0:
                _save(state)
                print(f"    [checkpoint] {len(state['candidates'])} candidates",
                      flush=True)
            time.sleep(0.8)
    _save(state)
    print(f"\nCandidates: {before} -> {len(state['candidates'])} (+{total_new})")


def _save(state):
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh)
    os.replace(tmp, STATE)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "discover"
    if cmd == "discover":
        discover()
    elif cmd == "harvest":
        harvest()
    else:
        print("usage: listicle_harvest.py [discover|harvest]")
