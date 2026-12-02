#!/usr/bin/env python3
"""Find broken external links on related-niche sites and create replacement drafts.

Safety: this script NEVER sends email. It only writes .eml files to broken_link_outbox/
and checkpoints broken_link_state.json. Run review manually, then send with your approved
process. Defaults are deliberately small and conservative.
"""
import concurrent.futures
import hashlib
import html
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from email.message import EmailMessage
from email.utils import formataddr, make_msgid
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
POOL = os.path.join(HERE, "outreach_pool.json")
POSTS = os.path.join(HERE, "slh_posts.json")
STATE = os.path.join(HERE, "broken_link_state.json")
OUTBOX = os.path.join(HERE, "broken_link_outbox")
SITE = "https://smartlifehubs.com"
SENDER = "SmartLifeHubs"
SENDER_EMAIL = "admin@smartlifehubs.com"
MAX_SITES = 30
MAX_PAGES_PER_SITE = 8
MAX_LINKS_PER_PAGE = 80
MAX_REQUESTS = 300
TIMEOUT = 12
UA = "Mozilla/5.0 (compatible; SmartLifeHubs broken-link audit/1.0)"
CTX = ssl.create_default_context()
STOP = re.compile(r"https?://(?:www\.)?(?:facebook|instagram|x|twitter|linkedin|pinterest|youtube|google)\.com", re.I)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
EMAIL_DENY = re.compile(r"(^name@|^your@|^you@|@provider\.com$|@example\.|^info@gmail\.com$)", re.I)


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.text = [], []
    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            d = dict(attrs)
            if d.get("href"):
                self.links.append((d.get("href", ""), d.get("rel", "")))
    def handle_data(self, data):
        self.text.append(data)


def load(name, default):
    try:
        with open(os.path.join(HERE, name), encoding="utf-8") as f: return json.load(f)
    except Exception: return default


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT, context=CTX) as r:
            body = r.read(900000)
            return r.status, r.geturl(), body.decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except Exception:
        return 0, url, ""


def urls_from_sitemap(url):
    # Only one sitemap level; intentionally conservative to avoid crawl explosions.
    status, final, text = fetch(url)
    if status != 200 or "<urlset" not in text.lower(): return []
    return [html.unescape(x) for x in re.findall(r"<loc>\s*(https?://[^<]+)", text, re.I)][:MAX_PAGES_PER_SITE]


def clean_page_url(url, base):
    u = urllib.parse.urljoin(base, html.unescape(url))
    p = urllib.parse.urlsplit(u)
    return urllib.parse.urlunsplit((p.scheme, p.netloc, p.path or "/", "", "")) if p.scheme in ("http", "https") else ""


def candidate_pages(pool):
    out = []
    for p in pool:
        domain = p.get("domain", "")
        if not domain or domain == "smartlifehubs.com": continue
        home = "https://" + domain + "/"
        out.append((domain, home))
        try: out.append((domain, p.get("url", "")))
        except Exception: pass
    seen, result = set(), []
    for d, u in out:
        u = clean_page_url(u, "https://" + d)
        if u and (d, u) not in seen:
            seen.add((d, u)); result.append((d, u))
    return result


def page_score(url, text):
    s = (url + " " + text[:50000]).lower()
    return sum(s.count(k) for k in ("resource", "best ", "top ", "review", "guide", "link", "recommend"))


def scan_site(domain, seed, requests_box):
    status, final, text = fetch(seed)
    requests_box[0] += 1
    if status != 200 or not text: return []
    parser = Links(); parser.feed(text)
    context = " ".join(parser.text)
    pages = [(final, context)]
    # Add likely resource/guide pages found in this page, but never crawl more than 8.
    for href, _ in parser.links[:100]:
        u = clean_page_url(href, final)
        if not u or urllib.parse.urlsplit(u).netloc != urllib.parse.urlsplit(final).netloc: continue
        if any(k in u.lower() for k in ("resource", "best-", "review", "guide", "recommend", "link")):
            if all(urllib.parse.urlsplit(u).path != urllib.parse.urlsplit(x[0]).path for x in pages):
                pages.append((u, ""))
    for u, _ in pages[1:]:
        if requests_box[0] >= MAX_REQUESTS: break
        s, f, t = fetch(u); requests_box[0] += 1
        if s == 200 and t: pages[pages.index((u, ""))] = (f, t)
    broken = []
    checked = set()
    for u, t in pages:
        p = Links()
        try: p.feed(t)
        except Exception: continue
        for href, _ in p.links[:MAX_LINKS_PER_PAGE]:
            target = clean_page_url(href, u)
            if not target or target in checked: continue
            checked.add(target)
            if STOP.search(target) or urllib.parse.urlsplit(target).netloc == urllib.parse.urlsplit(domain).netloc: continue
            s, _, _ = fetch(target); requests_box[0] += 1
            if s in (0, 404, 410, 500, 502, 503) and requests_box[0] <= MAX_REQUESTS:
                broken.append({"site": domain, "page": u, "broken": target})
    return broken


def post_match(text, posts):
    words = set(re.findall(r"[a-z0-9]{4,}", text.lower()))
    best, score = None, 0
    for p in posts:
        title = p.get("title", "")
        tw = set(re.findall(r"[a-z0-9]{4,}", title.lower()))
        n = len(words & tw)
        if n > score: best, score = p, n
    return best if score >= 2 else None


def draft(item, post, email):
    subject = f"Broken link on {urllib.parse.urlsplit(item['page']).netloc}: {post['title']}"
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = formataddr((SENDER, SENDER_EMAIL))
    msg["To"] = email
    msg["Message-ID"] = make_msgid(domain="smartlifehubs.com")
    msg["List-Unsubscribe"] = f"<mailto:{SENDER_EMAIL}?subject=unsubscribe>"
    msg.set_content(f"""Hi {urllib.parse.urlsplit(item['site']).netloc} team,

I was reading {item['page']} and noticed a broken link:

{item['broken']}

The page appears to reference this topic: {item['context'] or 'the linked resource'}.
Here is a relevant, current guide from SmartLifeHubs that may work as a replacement:

{post['link']}

If useful, please consider swapping the dead link for the relevant article. If the broken URL is intentional or a different source is preferred, no problem at all.

Thanks,
{SENDER}
{SITE}

---
If you would rather not hear from us, reply with "stop" and we will remove you immediately.
""")
    return msg


def main():
    pool = load("outreach_pool.json", [])
    posts = load("slh_posts.json", [])
    state = load("broken_link_state.json", {"seen": {}, "drafted": {}})
    by_domain = {p.get("domain", "").lower(): p for p in pool}
    seeds = candidate_pages(pool)[:MAX_SITES * 2]
    requests_box, found = [0], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        fs = [ex.submit(scan_site, d, u, requests_box) for d, u in seeds]
        for f in concurrent.futures.as_completed(fs): found.extend(f.result())
    os.makedirs(OUTBOX, exist_ok=True)
    new_drafts = 0
    for item in found:
        key = hashlib.sha256((item["site"] + item["page"] + item["broken"]).encode()).hexdigest()[:16]
        if key in state["seen"]: continue
        state["seen"][key] = {"found_at": __import__("datetime").datetime.utcnow().isoformat() + "Z", **item}
        p = by_domain.get(item["site"].lower(), {})
        email = p.get("email", "")
        if not email or EMAIL_DENY.search(email): continue
        post = post_match(item.get("context", "") or item["page"], posts)
        if not post: continue
        item["context"] = post["title"]
        fn = os.path.join(OUTBOX, f"{item['site'].replace('.', '_')}_{key}.eml")
        with open(fn, "wb") as f: f.write(bytes(draft(item, post, email)))
        state["drafted"][key] = {"email": email, "post": post["link"], "outbox": fn}
        new_drafts += 1
    save(STATE, state)
    save(os.path.join(HERE, "broken_link_findings.json"), found)
    print(f"sites scanned: {len(seeds)}; HTTP requests: {requests_box[0]}; broken links: {len(found)}; new drafts: {new_drafts}")
    print(f"drafts: {OUTBOX}")
    print("No email was sent. Review drafts before using an approved send process.")


if __name__ == "__main__": main()
