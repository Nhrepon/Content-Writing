#!/usr/bin/env python3
"""
Blog-comment backlink outreach — draft-first, rate-limited, dedup-tracked.

Modes:
  discover N    pick N verified blog candidates, fetch homepage, find article
                URLs -> comment_targets.json
  draft         fetch each article, extract title + lede, generate a
                title-aware comment -> comments_outbox/<domain>.comment
  send [--go]   dry-run by default; --go actually POSTs via wp-comments-post.php
  status        pipeline state

Reality notes
  - Nearly all blog comments are rel="nofollow": no direct PageRank, but real
    referral traffic + brand visibility + engagement signals.
  - The link goes ONLY in the comment form's website/URL field (standard,
    non-spammy). The body never carries a link or keyword stuffing.
  - WordPress comment forms: POST wp-comments-post.php with
    author/email/url/comment/comment_post_ID. Disqus / closed / logged-in-only
    comment sections are skipped.
  - Same suppression list + daily cap shared with outreach.py.
"""
import json
import os
import random
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html import unescape

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "outreach_state.json")
PROSPECTS = os.path.join(HERE, "prospects_state.json")
TARGETS = os.path.join(HERE, "comment_targets.json")
OUTBOX = os.path.join(HERE, "comments_outbox")

DAILY_CAP = 5
COMMENTER_NAME = "Smart Life Hubs"
COMMENTER_EMAIL = "admin@smartlifehubs.com"
COMMENTER_URL = "https://smartlifehubs.com"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

TEMPLATES = [
    "The bit about {topic} is a good one — that's exactly where most people "
    "overthink it. Appreciate you laying it out so plainly.",
    "Solid read. I'd never considered the {topic} angle in this light, so the "
    "walkthrough genuinely helped. Thanks for sharing.",
    "Useful breakdown. The {topic} section in particular feels like something "
    "worth bookmarking for reference. Cheers from a fellow enthusiast.",
    "Really clear explanation — the {topic} part was the missing piece for me. "
    "Keep these coming.",
    "Glad I clicked this one. The way you framed {topic} makes it much easier "
    "to act on. Will be sharing this with a friend who needs it.",
]


def load_state():
    s = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    s.setdefault("sent", {})
    s.setdefault("suppressed", {})
    s.setdefault("replied", {})
    s.setdefault("bounced", {})
    s.setdefault("commented", {})   # domain -> date
    return s


def save_state(s):
    json.dump(s, open(STATE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def fetch(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", "ignore")
    except Exception:
        return ""


def _feed_articles(dom):
    """Pull real article links from RSS/Atom feeds."""
    for feed_path in (f"https://{dom}/feed/", f"https://{dom}/rss",
                      f"https://{dom}/feed", f"https://www.{dom}/feed/"):
        xml = fetch(feed_path, timeout=10)
        if not xml or "<item" not in xml and "<entry" not in xml:
            continue
        # RSS item / Atom entry titles + links
        arts = []
        if "<item" in xml:
            items = re.findall(r"<item>(.*?)</item>", xml, re.S)
            for it in items[:5]:
                mt = re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", it, re.S)
                mu = re.search(r"<link>(.*?)</link>", it, re.S)
                if mt and mu:
                    arts.append((mu.group(1).strip(), clean(mt.group(1))))
        else:
            items = re.findall(r"<entry>(.*?)</entry>", xml, re.S)
            for it in items[:5]:
                mt = re.search(r"<title[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", it, re.S)
                mu = re.search(r'<link[^>]+href="([^"]+)"', it)
                if mt and mu:
                    arts.append((mu.group(1).strip(), clean(mt.group(1))))
        if arts:
            return [a for a in arts if a[0].startswith("http")]
    return []


def clean(s):
    s = unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return re.sub(r"\s+", " ", s).strip()


def topic_of(title):
    stop = {"the", "a", "an", "of", "for", "to", "in", "on", "at", "and",
            "or", "how", "why", "what", "when", "your", "you", "that", "is",
            "are", "do", "does", "with", "from", "into", "best", "top"}
    words = [w for w in re.findall(r"[A-Za-z']+", title.lower())
             if w not in stop and len(w) > 2]
    return " ".join(words[:4]) or title.lower()


# --- relevance gate -------------------------------------------------------
# SmartLifeHubs covers fitness gadgets, smart home and eco product roundups.
# Commenting on an unrelated blog (travel, banking, local services) reads as
# spam to both moderators and readers, so require topic overlap first.
NICHE = re.compile(
    r"(fitness|workout|exercise|gym|weight loss|weight ?gain|nutrition|diet|"
    r"smart ?home|smart ?(plug|bulb|lock|speaker|camera|watch|thermostat|hub)|"
    r"smartwatch|fitness ?tracker|wearable|bluetooth|\biot\b|home ?automation|"
    r"gadget|consumer (tech|electronic)|"
    r"\beco\b|sustainab|energy ?(saving|efficien)|solar|recycl|"
    r"household appliance)", re.I)
TITLE_ONLY = re.compile(
    r"(fitness|workout|exercise|gym|health|weight|smart|eco|energy|"
    r"sustainab|gadget|device|tech|wearable|diet|nutrition)", re.I)



def niche_score(title, body):
    """How well an article matches the site. Title hits count double."""
    t = len(NICHE.findall(title or ""))
    b = len(NICHE.findall((body or "")[:2500]))
    return 2 * t + b


def is_on_niche(title, body):
    """Require real topical overlap, not just roundup-shaped words."""
    title = title or ""
    strong_title = len(NICHE.findall(title))
    soft_title = len(TITLE_ONLY.findall(title))
    # One genuine niche word in the title is enough; "smart"/"tech"/"device"
    # alone are too common on tech blogs to count on their own.
    if strong_title >= 1 or soft_title >= 2:
        return True
    return niche_score(title, body) >= 4


def cmd_discover(n):
    state = load_state()
    done = set(state["commented"]) | set(state["suppressed"])
    pros = json.load(open(PROSPECTS, encoding="utf-8"))["candidates"]
    cands = []
    for dom, v in pros.items():
        if dom in done or dom in ("smartlifehubs.com",):
            continue
        ver = v.get("verified")
        if not ver or not ver.get("hits") or ver.get("status") != "ok":
            continue
        cands.append((dom, v.get("url", "")))
    random.Random(42).shuffle(cands)
    # Prefer on-niche domains: the prospect pool is mostly off-niche blogs
    # (travel, banking, local services) that can never pass the niche gate.
    # Feeds are fetched once here and reused in the loop below.
    feed_cache = {}

    def feed_of(dom):
        if dom not in feed_cache:
            feed_cache[dom] = _feed_articles(dom)
            time.sleep(0.2)
        return feed_cache[dom]

    cands.sort(key=lambda c: 0 if any(
        is_on_niche(a[1], "") for a in feed_of(c[0])[:3]) else 1)
    targets = []
    for dom, wfu in cands[:n]:
        arts = feed_of(dom)
        if arts:
            # keep 4 so cmd_draft has room to find one that clears the gate
            targets.append({"domain": dom, "wfu": wfu, "articles": arts[:4]})
            print(f"  {dom:<30} feed: {arts[0][1][:45]}")
            continue
        # no feed — fall back to homepage article links
        html = fetch(f"https://{dom}/")
        arts = re.findall(
            r'<a[^>]+href="(https?://(?:www\.)?' + re.escape(dom) +
            r'/[^"#?]*)"[^>]*>([^<]{8,90})</a>', html)
        seen, picked = set(), []
        for u, t in arts:
            t = clean(t)
            low = u.lower()
            if (any(x in low for x in (".pdf", "/tag/", "/category/",
                                       "/about", "/contact", "/privacy",
                                       "/write-for-us", "/wp-", "?p=",
                                       "#comment", "/feed", "/author",
                                       "/page/"))
                    or t.lower() in ("home", "read more", "continue reading",
                                     "services", "our services", "about us",
                                     "contact us", "contact", "terms",
                                     "terms & conditions", "privacy policy",
                                     "cookie policy", "advanced search",
                                     "search", "coupon database", "cart",
                                     "checkout", "login", "register", "shop",
                                     "products", "categories", "menu",
                                     "blog", "blog home", "reviews",
                                     "press", "careers", "faq", "help",
                                     "features", "pricing", "my account",
                                     "disclaimer", "dollar general",
                                     "figma templates", "central asia",
                                     "service", "services")):
                continue
            if u not in seen:
                seen.add(u)
                picked.append((u, t))
            if len(picked) >= 4:
                break
        if picked:
            targets.append({"domain": dom, "wfu": wfu, "articles": picked[:4]})
            print(f"  {dom:<30} homepage: {picked[0][1][:45]}")
        else:
            print(f"  {dom:<30} no real articles found, skip")
        time.sleep(0.4)
    old = json.load(open(TARGETS, encoding="utf-8")) if os.path.exists(TARGETS) else []
    have = {t["domain"] for t in old}
    fresh = [t for t in targets if t["domain"] not in have]
    json.dump(old + fresh, open(TARGETS, "w", encoding="utf-8"), indent=1)
    print(f"\ntargets: {len(old) + len(fresh)} total "
          f"({len(fresh)} new, {len(targets) - len(fresh)} already known)")


def cmd_draft():
    if not os.path.exists(TARGETS):
        print("no comment_targets.json — run `discover` first")
        return
    state = load_state()
    done = set(state["commented"]) | set(state["suppressed"])
    targets = json.load(open(TARGETS, encoding="utf-8"))
    os.makedirs(OUTBOX, exist_ok=True)
    made = 0
    for t in targets:
        if t["domain"] in done:
            continue
        out_path = os.path.join(OUTBOX, t["domain"] + ".comment")
        if os.path.exists(out_path):
            continue
        # Walk the site's article list until one passes both the junk filter
        # and the niche gate — the feed's first entry is often unrelated.
        picked = None
        for art in t["articles"][:4]:
            title = clean(art[1]).lower()
            if re.search(r"(sign in|sign up|login|log in|register|my account|"
                         r"cart|checkout|terms and conditions|terms of service|"
                         r"privacy policy|disclaimer|about us|contact us|refund|"
                         r"shipping|faq|help center)", title):
                print(f"  {t['domain']:<30} junk article \"{art[1][:40]}\", skip")
                continue
            html = fetch(art[0])
            if not html:
                print(f"  {t['domain']:<30} article fetch failed, skip")
                continue
            # only keep targets with a real, submittable WP comment form
            if not re.search(r"name=['\"]comment_post_ID['\"]\s+value=['\"]\d+['\"]", html):
                print(f"  {t['domain']:<30} no WP comment form (Disqus/closed/AJAX), skip")
                continue
            m = re.search(r"<p[^>]*>(.{80,2000}?)</p>", html, re.S)
            body = clean(m.group(1)) if m else ""
            if not body:
                m = re.search(r"<article[^>]*>(.{100,3000}?)</article>", html, re.S)
                body = clean(m.group(1)[:1200] if m else "")
            if not is_on_niche(art[1], body):
                print(f"  {t['domain']:<30} off-niche \"{art[1][:40]}\", skip")
                continue
            picked = (art, body)
            break
        if not picked:
            continue
        art, body = picked
        topic = topic_of(art[1])
        template = random.Random(t["domain"]).choice(TEMPLATES)
        comment = template.replace("{topic}", topic)
        meta = {
            "domain": t["domain"], "article_url": art[0],
            "article_title": art[1][:100], "form_url": t["wfu"],
            "comment": comment, "author": COMMENTER_NAME,
            "email": COMMENTER_EMAIL, "url": COMMENTER_URL,
            "topic": topic, "article_excerpt": body[:400],
        }
        json.dump(meta, open(out_path, "w", encoding="utf-8"), indent=1,
                  ensure_ascii=False)
        print(f"  drafted: {t['domain']:<30} on \"{art[1][:48]}\"")
        made += 1
        time.sleep(0.4)
    print(f"\n{made} comment draft(s) in {OUTBOX} — review, then `send --go`")


def _real_send(meta):
    url = meta["article_url"]
    html = fetch(url)
    m = re.search(r"name=['\"]comment_post_ID['\"]\s+value=['\"](\d+)['\"]", html)
    if not m:
        return False, "no WP comment form (Disqus/closed/login-only)"
    form = "https://" + urllib.parse.urlparse(url).netloc + "/wp-comments-post.php"
    data = urllib.parse.urlencode({
        "author": meta["author"], "email": meta["email"], "url": meta["url"],
        "comment": meta["comment"], "comment_post_ID": m.group(1),
        "submit": "Post Comment",
    }).encode()
    req = urllib.request.Request(form, data=data, headers={
        "User-Agent": UA,
        "Content-Type": "application/x-www-form-urlencoded",
        "Referer": url,
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            final = r.geturl()
        if "wp-admin" in final or final != form:
            ok = ("approved" in final.lower() or "comment" in final.lower()
                  or "moderation" in final.lower())
            return ok, f"redirect {final[:80]}"
        return True, "200"
    except TimeoutError:
        # request was delivered; server just never replied (slow moderation page).
        # treat as posted-unknown so the draft is retired, never double-POSTed.
        return True, "posted? (response timeout, assume moderation queue)"
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def cmd_send(go=False):
    state = load_state()
    if not os.path.isdir(OUTBOX):
        print("no comments_outbox/ — run `draft` first")
        return
    files = sorted(f for f in os.listdir(OUTBOX) if f.endswith(".comment"))
    if not files:
        print("outbox empty")
        return
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    done_today = sum(1 for d in state["commented"].values() if d == today)
    room = max(0, DAILY_CAP - done_today)
    if room == 0:
        print(f"daily cap reached ({done_today}/{DAILY_CAP}) — nothing done")
        return
    ok = 0
    for fn in files[:room]:
        meta = json.load(open(os.path.join(OUTBOX, fn), encoding="utf-8"))
        if meta["domain"] in state["commented"]:
            os.remove(os.path.join(OUTBOX, fn))
            continue
        if not go:
            print(f"  [dry-run] would comment on {meta['article_url']}")
            continue
        success, note = _real_send(meta)
        if success:
            state["commented"][meta["domain"]] = today
            save_state(state)
            os.remove(os.path.join(OUTBOX, fn))
            ok += 1
            print(f"  commented: {meta['domain']:<28} ({note})")
        else:
            print(f"  FAIL: {meta['domain']:<28} {note}")
        time.sleep(10)
    if not go:
        print(f"\nDRY-RUN — {room} would be sent. Re-run with `--go` to actually post.")
    print(f"\ndone. lifetime comments: {len(state['commented'])}")


def cmd_status():
    state = load_state()
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    ob = len([f for f in os.listdir(OUTBOX) if f.endswith(".comment")]) \
        if os.path.isdir(OUTBOX) else 0
    tar = len(json.load(open(TARGETS, encoding="utf-8"))) \
        if os.path.exists(TARGETS) else 0
    print(f"targets discovered:    {tar}")
    print(f"drafts in outbox:      {ob}")
    print(f"comments lifetime:     {len(state['commented'])}")
    print("".join(f"  {d}: {v}\n" for d, v in
                  sorted(state['commented'].items())) or "  (none yet)\n")
    print(f"comments today:        {sum(1 for d in state['commented'].values() if d == today)}/{DAILY_CAP}")
    print(f"suppressed:            {len(state['suppressed'])}")


if __name__ == "__main__":
    args = sys.argv[1:]
    cmd = args[0] if args else "status"
    if cmd == "discover":
        cmd_discover(int(args[1]) if len(args) > 1 else 20)
    elif cmd == "draft":
        cmd_draft()
    elif cmd == "send":
        cmd_send(go="--go" in args)
    elif cmd == "status":
        cmd_status()
    else:
        print(__doc__)