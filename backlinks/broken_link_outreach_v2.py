#!/usr/bin/env python3
"""Broken-link replacement prospecting, v2.

Fixes over the original broken_link_outreach.py:
  1. ANCHOR TEXT IS CAPTURED. The old script matched a replacement post against the
     *page URL*, which almost never contains topical words, so post_match() fell
     through to the page path and the drafts were near-random. Anchor text is the
     only reliable signal for what a dead link was pointing at.
  2. NON-RESOURCE LINKS ARE EXCLUDED. The old run produced two findings, both false
     positives: a WhatsApp share endpoint (https://api.whatsapp.com/send) and a live
     site (sehat.com) that answered 403 to a bot UA. Share/mailto/tel/javascript
     links are now dropped, and 403/429 are treated as "unknown", not "broken".
  3. NO BARE-URL COMPARISON. Matching only http(s) with a path, and skipping
     anything that isn't a plausible editorial link.
  4. TOPICAL GATE ON THE ANCHOR. A dead link only earns outreach if the anchor text
     overlaps a real post title. Otherwise we're emailing people about a broken
     Terms-of-Service link, which burns domain reputation.
  5. pages.index() is gone -- the old (u, "") tuple lookup matched by value and
     would silently rewrite the wrong page.

NEVER sends email. Writes .eml drafts to broken_link_outbox/ for manual review.
"""
import concurrent.futures, hashlib, html, json, os, re, ssl, sys, time
import urllib.error, urllib.parse, urllib.request
from email.message import EmailMessage
from email.utils import formataddr, make_msgid
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
POOL = os.path.join(HERE, "broken_link_pool.json")
POSTS = os.path.join(HERE, "slh_posts.json")
STATE = os.path.join(HERE, "broken_link_state.json")
FINDINGS = os.path.join(HERE, "broken_link_findings.json")
OUTBOX = os.path.join(HERE, "broken_link_outbox")
SITE = "https://smartlifehubs.com"
SENDER = "SmartLifeHubs"
SENDER_EMAIL = "admin@smartlifehubs.com"

MAX_SITES = int(os.environ.get("BL_MAX_SITES", "40"))
MAX_PAGES_PER_SITE = 6
MAX_LINKS_PER_PAGE = 120
MAX_REQUESTS = int(os.environ.get("BL_MAX_REQUESTS", "600"))
TIMEOUT = 12
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
CTX = ssl.create_default_context()

# Never contact these -- social, marketplaces, CDN/asset hosts, analytics.
# amazon/amzn/retailers added after calibration: they serve 404 to non-browser
# clients as an anti-bot measure, so a 404 from them is NOT evidence of a dead link.
# Verified 27 Sep: amzn.to/2FzypTa returned 404 but redirects to a LIVE Amazon product.
SKIP_HOST = re.compile(
    r"(facebook|instagram|twitter|x\.com|linkedin|pinterest|youtube|youtu\.be|tiktok|reddit"
    r"|whatsapp|telegram|wa\.me|t\.co|amazon|ebay|etsy|walmart|alibaba|shopify|paypal|stripe"
    r"|google|gstatic|doubleclick|googletag|fonts\.g|jquery|bootstrap|cdn|cloudflare|wp\.com"
    r"|wordpress|gravatar|sentry|schema\.org|w3\.org|apple\.com|play\.google)", re.I)
SKIP_EXT = re.compile(r"\.(jpg|jpeg|png|gif|webp|svg|pdf|zip|mp3|mp4|xml|json|css|js|ico)(\?|$)", re.I)
SKIP_SCHEME = re.compile(r"^(mailto:|tel:|javascript:|sms:|ftp:|#|data:)", re.I)
# Link types that are never an editorial citation.
BORING_ANCHOR = re.compile(
    r"^(home|about|contact|privacy|terms|cookie|login|sign ?in|sign ?up|register|menu|"
    r"next|prev|previous|read more|click here|here|link|source|subscribe|newsletter|"
    r"advertise|submit|advertise with us|all rights reserved|copyright|sitemap|rss|feed)$", re.I)
STOPWORDS = set("""the a an and or of for to in on with best top guide review reviews of 2026
2025 2024 you your our my is are vs versus how what why when which choose buying buy
""".split())


class PageParser(HTMLParser):
    """Collects (href, anchor_text) pairs plus raw tag attributes."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.text = []
        self._stack = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            d = dict(attrs)
            if d.get("href"):
                self._stack.append([d["href"], []])
        if tag.lower() in ("script", "style"):
            self._stack.append(None)

    def handle_endtag(self, tag):
        if self._stack and tag.lower() in ("a", "script", "style"):
            item = self._stack.pop()
            if item and tag.lower() == "a":
                self.links.append((item[0], " ".join("".join(item[1]).split())))
            elif item is None and tag.lower() in ("script", "style"):
                pass

    def handle_data(self, data):
        self.text.append(data)
        for item in self._stack:
            if item is not None:
                item[1].append(data)


def load(name, default):
    try:
        with open(os.path.join(HERE, name), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    os.replace(tmp, path)


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "en-US,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT, context=CTX) as r:
            return r.status, r.geturl(), r.read(800000).decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except Exception:
        return 0, url, ""


def norm(url, base):
    u = urllib.parse.urljoin(base, html.unescape(url.strip()))
    p = urllib.parse.urlsplit(u)
    if p.scheme not in ("http", "https") or not p.netloc:
        return ""
    path = p.path or "/"
    return urllib.parse.urlunsplit((p.scheme, p.netloc, path, "", ""))


def editorial_link(target, anchor, site_netloc):
    """Is this plausibly an editorial citation we'd want replaced?"""
    if not target or SKIP_SCHEME.match(target):
        return False
    t = norm(target, "https://" + site_netloc)
    if not t or SKIP_EXT.search(t) or SKIP_HOST.search(t):
        return False
    if urllib.parse.urlsplit(t).netloc.lower().removeprefix("www.") == site_netloc.lower().removeprefix("www."):
        return False
    a = (anchor or "").strip()
    if not a or len(a) < 3 or BORING_ANCHOR.match(a):
        return False
    if re.match(r"^https?://", a):          # bare URL as anchor = no topic signal
        return False
    # A phone number, price, handle or single generic word used as an href target is
    # a mailto/tel mis-link or a share button, not a citation. v1 pass produced
    # "http://+91 8561092679/" and "Order Now" as "broken links".
    if re.search(r"\d{4,}", a):
        return False
    if len(re.findall(r"[A-Za-z]{3,}", a)) < 2:
        return False
    return True


# Anchors that indicate the link was meant to point at one of THEIR OWN pages
# (write-for-us, contact, about). A dead one of these is a genuine site bug worth
# reporting -- it is a courtesy heads-up, NOT a backlink play, and is drafted as such.
OWN_PAGE_ANCHOR = re.compile(
    r"(contributor guidelines|write for us|write-for-us|guest ?post|submit.{0,12}(article|post|guide)"
    r"|editorial guidelines|contact (us|page|me)|about (us|page)|newsletter|subscribe|advertis)", re.I)


def content_words(text):
    ws = re.findall(r"[a-z]{4,}", (text or "").lower())
    return {w for w in ws if w not in STOPWORDS}


def scan_site(domain, seeds, box):
    """Return (broken_findings, page_list)."""
    findings, pages = [], []
    checked = set()
    for seed in seeds[:MAX_PAGES_PER_SITE]:
        if box[0] >= MAX_REQUESTS:
            break
        st, final, text = fetch(seed)
        box[0] += 1
        if st != 200 or not text:
            continue
        pages.append(final)
        p = PageParser()
        try:
            p.feed(text)
        except Exception:
            continue
        # find more candidate pages on this site (resource/guide/roundup style)
        for href, _ in p.links[:150]:
            u = norm(href, final)
            if not u:
                continue
            pu = urllib.parse.urlsplit(u)
            if pu.netloc.lower().removeprefix("www.") != urllib.parse.urlsplit(final).netloc.lower().removeprefix("www."):
                continue
            low = pu.path.lower()
            if any(k in low for k in ("/resource", "best-", "review", "guide", "recommend", "/links", "/link", "tools", "checklist")):
                if u not in pages and u not in seeds:
                    seeds.append(u)

        for href, anchor in p.links[:MAX_LINKS_PER_PAGE]:
            if not editorial_link(href, anchor, urllib.parse.urlsplit(final).netloc):
                continue
            target = norm(href, final)
            if not target or target in checked:
                continue
            checked.add(target)
            if box[0] >= MAX_REQUESTS:
                break
            s, _, _ = fetch(target)
            box[0] += 1
            # 403/429 = bot-blocked or rate-limited, NOT proof of a dead link.
            if s in (0, 404, 410, 500, 502, 503):
                findings.append({"site": domain, "page": final, "broken": target,
                                 "anchor": anchor, "status": s})
    return findings, pages


def match_post(anchor, posts, posts_by_words):
    """Pick the best post by content-word overlap with the anchor text."""
    words = content_words(anchor)
    if len(words) < 2:
        return None, 0
    best, score = None, 0
    for p in posts:
        n = len(words & posts_by_words[p["id"]])
        if n > score:
            best, score = p, n
    # require at least 2 shared meaningful words
    return (best, score) if score >= 2 else (None, score)


def main():
    pool = load(os.path.basename(POOL), [])
    posts = load("slh_posts.json", [])
    if not posts:
        print("FATAL: slh_posts.json is empty. Run the WP post fetch first.")
        return
    state = load("broken_link_state.json", {"seen": {}, "drafted": {}})
    by_domain = {p.get("domain", "").lower(): p for p in pool}

    posts_by_words = {p["id"]: content_words(p["title"]) for p in posts}

    site_seeds = []
    # Resource pages harvested from sitemaps are the real seed for this channel --
    # a homepage and a write-for-us page carry no external citations, a roundup does.
    rp_path = os.path.join(HERE, "resource_pages.json")
    resource = {}
    if os.path.exists(rp_path):
        try:
            resource = load("resource_pages.json", {})
        except Exception:
            resource = {}
    by_domain_all = {p.get("domain", "").lower(): p for p in pool}

    for domain, pages in resource.items():
        n = int(os.environ.get("BL_PAGES_PER_SITE", "6"))
        site_seeds.append((domain, pages[:n]))

    # fall back to homepage seeds for pool domains with no harvested resource pages
    rp_domains = {d.lower().removeprefix("www.") for d in resource}
    for p in pool:
        d = p.get("domain", "")
        if d and d.lower().removeprefix("www.") not in rp_domains:
            site_seeds.append((d, ["https://" + d + "/", p.get("url", "") or "https://" + d + "/"]))
    site_seeds = site_seeds[:MAX_SITES]
    print("seed sites:", len(site_seeds), "| from resource pages:", len(resource),
          "| posts available:", len(posts))

    box, found = [0], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(scan_site, d, list(s), box): d for d, s in site_seeds}
        for i, f in enumerate(concurrent.futures.as_completed(futs), 1):
            try:
                res, _ = f.result()
                found.extend(res)
            except Exception as e:
                print("  scan error", futs[f], type(e).__name__)
            if i % 10 == 0:
                print("  scanned", i, "requests", box[0], "broken", len(found), flush=True)

    os.makedirs(OUTBOX, exist_ok=True)
    new = 0
    for item in found:
        key = hashlib.sha256((item["site"] + item["page"] + item["broken"]).encode()).hexdigest()[:16]
        if key in state["seen"]:
            continue
        state["seen"][key] = dict(item, found_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        post, score = match_post(item["anchor"], posts, posts_by_words)
        if not post:
            continue
        entry = by_domain.get(item["site"].lower(), {})
        email = entry.get("email", "")
        if not email:
            continue
        fn = os.path.join(OUTBOX, f"{item['site'].replace('.', '_')}_{key}.eml")
        with open(fn, "wb") as fh:
            fh.write(bytes(draft_email(item, post, email, score)))
        state["drafted"][key] = {"email": email, "post": post["link"], "anchor": item["anchor"], "outbox": fn}
        new += 1

    save(STATE, state)
    save(FINDINGS, found)
    print(f"requests: {box[0]} | broken candidates: {len(found)} | new drafts: {new}")
    print("drafts ->", OUTBOX)
    print("NO EMAIL SENT. Review drafts before sending.")


def draft_email(item, post, email, score):
    site = urllib.parse.urlsplit(item["site"]).netloc
    page = item["page"]
    msg = EmailMessage()
    msg["Subject"] = f"Broken link on {site}: \"{item['anchor']}\""
    msg["From"] = formataddr((SENDER, SENDER_EMAIL))
    msg["To"] = email
    msg["Message-ID"] = make_msgid(domain="smartlifehubs.com")
    msg["List-Unsubscribe"] = f"<mailto:{SENDER_EMAIL}?subject=unsubscribe>"
    msg.set_content(f"""Hi {site} team,

I was reading this page on your site:

{page}

and the link labelled "{item['anchor']}" appears to be dead (it returned
{item['status']} when I followed it).

If that was meant to point to a guide or reference on the same topic, here is a
current one you may be able to use instead:

{post['title']}
{post['link']}

If you'd prefer a different source, or the link was meant to go somewhere else
entirely, just ignore this -- no problem at all.

Thanks for your time,
{SENDER}
{SITE}

---
If you would rather not hear from us, reply "stop" and we'll remove you.
""")
    return msg


if __name__ == "__main__":
    main()
