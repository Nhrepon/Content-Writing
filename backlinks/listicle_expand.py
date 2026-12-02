#!/usr/bin/env python3
"""
Expand the prospect list via guest-post aggregator listicles.

Several candidates already harvested ARE listicles ("300 technology blogs that
accept guest posts" etc.). Each one links to dozens/hundreds of real guest-post
pages. Fetching them needs no search engine, so this works even while DDG is
IP-blocked.

    python listicle_expand.py        -> fetch listicles, merge new candidates
"""
import json
import os
import re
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

# Listicles already harvested as candidates (real URLs from our own state), plus
# a few well-known multi-niche guest-post directories.
SEEDS = [
    "https://www.writeforustechnology.com/tech-guest-post-sites/",
    "https://blogheist.com/technology-guest-posting-sites-list/",
    "https://www.theseolabs.com/guest-posting-sites/300-technology-blogs-that-accept-guest-posts/",
    "https://miska.co.in/free-technology-guest-posting-sites/",
    "https://www.writeforushealth.com/",
    "https://www.freedomwithwriting.com/",
]

# Only treat a link as a prospect if the anchor or nearby text smells like a
# guest-post / write-for-us offering.
LINK_HINTS = ("write for us", "guest post", "guest article", "submit", "contribute",
              "guest blogging", "write-for-us", "writeforus")
PATH_HINTS = ("write-for-us", "write_for_us", "writeforus", "guest-post",
              "guest_post", "guestpost", "submit-a-guest", "submit-guest-post",
              "contribute", "submit-an-article", "guest-author")


def harvest_listicle(url):
    """Return [(url, title)] of prospect-looking links on a listicle page."""
    try:
        html = pf.get(url, timeout=25)
    except Exception as exc:
        print(f"  x {url} -> {type(exc).__name__}", flush=True)
        return []
    out = []
    for m in re.finditer(r'<a([^>]*?)href="(https?://[^"]+)"([^>]*)>(.*?)</a>',
                         html, re.S | re.I):
        href = m.group(2)
        attrs = (m.group(1) + " " + m.group(3)).lower()
        text = re.sub(r"\s+", " ", pf.TAG_RE.sub("", m.group(4))).strip().lower()
        dom = pf.root_domain(href)
        if not dom or dom in pf.BLOCKED:
            continue
        path = urllib.parse.urlparse(href).path.lower()
        # heuristic: path-based (write-for-us pages) OR anchor text based
        if any(h in path for h in PATH_HINTS) or any(h in text for h in LINK_HINTS):
            title = re.sub(r"\s+", " ", pf.TAG_RE.sub("", m.group(4))).strip()
            out.append((href, title[:140]))
    # dedupe by domain, keep first
    seen, uniq = set(), []
    for href, title in out:
        d = pf.root_domain(href)
        if d in seen:
            continue
        seen.add(d)
        uniq.append((href, title))
    return uniq


def main():
    state = json.load(open(STATE, encoding="utf-8"))
    before = len(state["candidates"])
    total_new = 0
    for url in SEEDS:
        print(f"[listicle] {url}", flush=True)
        links = harvest_listicle(url)
        added = 0
        for href, title in links:
            dom = pf.root_domain(href)
            if dom in state["candidates"]:
                continue
            state["candidates"][dom] = {
                "domain": dom, "url": href, "title": title,
                "query": "listicle:" + pf.root_domain(url),
                "verified": None,
            }
            added += 1
        total_new += added
        print(f"    {len(links)} prospect links, +{added} new", flush=True)
        time.sleep(1.5)
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh)
    os.replace(tmp, STATE)
    print(f"\nCandidates: {before} -> {len(state['candidates'])} "
          f"(+{total_new} from listicles)", flush=True)


if __name__ == "__main__":
    main()
