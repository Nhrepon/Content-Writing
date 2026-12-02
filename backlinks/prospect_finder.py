#!/usr/bin/env python3
"""
SmartLifeHubs backlink prospect finder.

Phase 1 (fetch): query DuckDuckGo's HTML endpoint for niche x intent
combinations ("fitness" + "write for us", etc.), harvest result URLs.
Phase 2 (verify): fetch each candidate page, confirm it really accepts
contributions, pull contact emails, record word count.

State is saved to prospects_state.json so either phase can be re-run.
Output: prospects.csv (verified, scored) + prospects_raw.csv (all hits).
"""
import csv
import json
import random
import re
import sys
import time
import urllib.parse
import urllib.request
from html import unescape

HERE = "C:/Users/NHRepon/Desktop/content"
STATE = HERE + "/prospects_state.json"
OUT_CSV = HERE + "/prospects.csv"
RAW_CSV = HERE + "/prospects_raw.csv"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

NICHES = [
    "fitness", "exercise", "weight loss", "workout", "strength training",
    "smart home", "home gym", "health and wellness", "wellness", "nutrition",
    "healthy eating", "gadgets", "tech gadgets", "wearable technology",
    "fitness tech", "eco friendly", "sustainability", "green living",
    "home office", "ergonomics", "pet care", "dogs", "cats", "beauty",
    "skincare", "hair care", "sleep", "recovery", "cycling", "e-bikes",
    "home security", "kitchen", "coffee", "gardening", "parenting", "baby",
    "self improvement", "life hacks", "air quality", "massage therapy",
]

INTENTS = [
    '"write for us"', '"guest post"', '"submit a guest post"',
    '"guest post guidelines"', '"contribute to"', '"become a contributor"',
    '"submit an article"', '"guest author"', '"contributor guidelines"',
    '"write for us" blog',
]

RESOURCE_QUERIES = [
    '"best fitness blogs"', '"top smart home blogs"', '"fitness resources"',
    '"health and wellness resources"', '"best workout blogs"',
    '"top wellness websites"', '"best home gym resources"',
    '"smart home resources"', '"best nutrition blogs"',
    '"top eco friendly blogs"', '"green living resources"',
    '"best tech gadget blogs"', '"wearable technology resources"',
    '"exercise resources"', '"best healthy living blogs"',
]

VERIFY_KEYWORDS = [
    "write for us", "guest post", "guest article", "submit a guest",
    "contributor", "contribute", "submission", "submit an article",
    "editorial calendar", "guest author", "become a contributor",
    "guest contributor", "accept guest posts", "guest blogging",
]

# Domains that are never real outreach targets.
BLOCKED = {
    "pinterest.com", "facebook.com", "twitter.com", "x.com", "linkedin.com",
    "instagram.com", "youtube.com", "reddit.com", "quora.com", "wikipedia.org",
    "medium.com", "hubpages.com", "blogger.com", "wordpress.com",
    "linkedin.co.uk", "apple.com", "amazon.com", "ebay.com", "walmart.com",
    "target.com", "shopify.com", "squarespace.com", "wix.com", "godaddy.com",
    "smartlifehubs.com", "smartlifehubs.nhrepon.com", "fiverr.com",
    "upwork.com", "freelancer.com", "peopleperhour.com",
    "guestpost.com", "guestposting.com", "adsguestpost.com", "outreachmonks.com",
    "fatjoe.com", "thehoth.com", "seoclerks.com", "blackhatworld.com",
    "warez", "torrent", "pdfdrive", "scribd.com", "docplayer.net",
    "sitejot.com", "socialbookmark",
}

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
TAG_RE = re.compile(r"<[^>]+>")
SCRIPT_RE = re.compile(r"<(script|style|noscript)[^>]*>.*?</\1>", re.S | re.I)


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    for enc in ("utf-8", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", "ignore")


def root_domain(url):
    try:
        netloc = urllib.parse.urlparse(url).netloc.lower()
    except Exception:
        return ""
    netloc = netloc.split(":")[0]
    parts = netloc.split(".")
    if len(parts) > 2 and parts[-2] in ("co", "com", "org", "net", "edu", "gov",
                                        "ac", "me", "io"):
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def ddg_results(query, max_attempts=3):
    """Yield (url, title) from DuckDuckGo HTML endpoint."""
    url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
    for attempt in range(max_attempts):
        try:
            html = get(url)
            break
        except Exception as exc:
            if attempt == max_attempts - 1:
                print(f"  !! ddg fail [{query}]: {exc}", flush=True)
                return []
            time.sleep(3 + attempt * 3)
    out = []
    for m in re.finditer(r'<a[^>]*class="[^"]*result__a[^"]*"[^>]*href="([^"]+)"',
                         html, re.I):
        href = m.group(1)
        mm = re.search(r"uddg=([^&\"]+)", href)
        if mm:
            href = urllib.parse.unquote(mm.group(1))
        if not href.startswith("http"):
            continue
        # title follows the href in the same anchor
        tail = html[m.end():m.end() + 400]
        tm = re.search(r">(.*?)</a>", tail, re.S)
        title = unescape(TAG_RE.sub("", tm.group(1))) if tm else ""
        title = re.sub(r"\s+", " ", title).strip()
        out.append((href, title))
    if not out:  # older DDG layout fallback
        for m in re.finditer(r'<h2[^>]*>\s*<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
                             html, re.S):
            href, title = m.group(1), unescape(TAG_RE.sub("", m.group(2)))
            if href.startswith("http"):
                out.append((href, re.sub(r"\s+", " ", title).strip()))
    return out


def load_state():
    try:
        with open(STATE, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {"candidates": {}, "verified": {}, "done_queries": []}


def save_state(state):
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh)
    import os
    os.replace(tmp, STATE)


def phase_fetch():
    state = load_state()
    queries = [f"{n} {i}" for n in NICHES for i in INTENTS] + RESOURCE_QUERIES
    todo = [q for q in queries if q not in state["done_queries"]]
    print(f"Phase 1: {len(todo)} queries to run "
          f"({len(queries) - len(todo)} already done)", flush=True)
    for i, q in enumerate(todo, 1):
        print(f"[{i}/{len(todo)}] {q}", flush=True)
        for url, title in ddg_results(q):
            dom = root_domain(url)
            if not dom or dom in BLOCKED:
                continue
            if dom in state["candidates"]:
                continue
            state["candidates"][dom] = {
                "domain": dom, "url": url, "title": title, "query": q,
                "verified": None,
            }
        state["done_queries"].append(q)
        # checkpoint every 10 queries so we never lose work
        if i % 10 == 0:
            save_state(state)
        time.sleep(random.uniform(2.0, 4.0))
    save_state(state)
    print(f"Phase 1 done. {len(state['candidates'])} unique candidate domains.",
          flush=True)


def phase_verify(limit=None):
    state = load_state()
    cands = state["candidates"]
    pending = [d for d, c in cands.items() if c["verified"] is None]
    if limit:
        pending = pending[:limit]
    print(f"Phase 2: verifying {len(pending)} pages...", flush=True)
    for i, dom in enumerate(pending, 1):
        rec = cands[dom]
        try:
            html = get(rec["url"], timeout=20)
        except Exception as exc:
            rec["verified"] = {"status": f"error: {type(exc).__name__}",
                               "score": 0}
            print(f"  x {dom} ({type(exc).__name__})", flush=True)
            time.sleep(1.0)
            continue
        body = SCRIPT_RE.sub(" ", html.lower())
        text = TAG_RE.sub(" ", body)
        text = re.sub(r"\s+", " ", text)
        words = len(text.split())
        hits = [k for k in VERIFY_KEYWORDS if k in text]
        emails = list({e for e in EMAIL_RE.findall(html.lower())
                       if not e.endswith((".png", ".jpg", ".jpeg", ".gif"))
                       and "sentry" not in e and "example.com" not in e
                       and len(e) < 60})[:3]
        rec["verified"] = {
            "status": "ok", "words": words, "hits": hits,
            "emails": emails,
            "score": len(hits) * 10 + min(words // 200, 10) + (5 if emails else 0),
        }
        flag = "+" if hits else "-"
        print(f"  {flag} {dom} words={words} hits={len(hits)} "
              f"mail={len(emails)}", flush=True)
        if i % 25 == 0:
            save_state(state)
        time.sleep(random.uniform(0.8, 2.0))
    save_state(state)
    write_csvs(state)
    print("Phase 2 done.", flush=True)


def write_csvs(state):
    rows = []
    for dom, rec in state["candidates"].items():
        v = rec.get("verified") or {}
        rows.append({
            "domain": dom,
            "url": rec["url"],
            "title": (rec["title"] or "")[:120],
            "found_via": rec["query"],
            "status": v.get("status", ""),
            "onpage_signals": "; ".join(v.get("hits", [])),
            "emails": "; ".join(v.get("emails", [])),
            "word_count": v.get("words", ""),
            "score": v.get("score", ""),
        })
    rows.sort(key=lambda r: (-(r["score"] or 0), r["domain"]))
    fields = list(rows[0].keys())
    with open(RAW_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    good = [r for r in rows if r["status"] == "ok" and r["onpage_signals"]]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(good)
    print(f"Wrote {OUT_CSV} ({len(good)} verified) and "
          f"{RAW_CSV} ({len(rows)} total).", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "fetch"
    if cmd == "fetch":
        phase_fetch()
    elif cmd == "verify":
        phase_verify(limit=int(sys.argv[2]) if len(sys.argv) > 2 else None)
    elif cmd == "csv":
        write_csvs(load_state())
    elif cmd == "all":
        phase_fetch()
        phase_verify()
    else:
        print("usage: prospect_finder.py [fetch|verify [N]|csv|all]")
