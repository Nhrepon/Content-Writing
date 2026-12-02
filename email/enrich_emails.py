#!/usr/bin/env python3
"""Enrich emails for verified prospects that have no usable address in prospects.csv.

148 of 320 verified prospects were dropped for lack of an email, which is what
starved the pool. For each of those, fetch the prospect's contribution page plus
its /contact, /about, /contact-us variants and extract real addresses.

Read-only against the network; writes outreach_pool_enriched.json.
NEVER sends email.
"""
import concurrent.futures, csv, json, os, re, ssl, sys, urllib.error, urllib.request
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
SELF = "smartlifehubs.com"
UA = "Mozilla/5.0 (compatible; SmartLifeHubs contact-lookup/1.0)"
TIMEOUT = 12
CTX = ssl.create_default_context()

PLACEHOLDER = re.compile(
    r"(^name@|^your@|^you@|@provider\.com$|@example\.|^info@gmail\.com$|@sentry\.io$|@wixpress\.com$"
    r"|@domain\.com|your-?email|test@|@email\.com$|noreply|no-?reply|donotreply|abuse@|postmaster)",
    re.I,
)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
FREE_MAIL = re.compile(r"@(gmail|yahoo|hotmail|outlook|mail|aol|proton(mail)?|gmx)\.", re.I)

CONTACT_PATHS = ["/contact", "/contact-us", "/contact/", "/about", "/about-us", "/about/contact",
                 "/get-in-touch", "/write-for-us", "/contribute", "/editorial", "/hello"]


class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.buf = []

    def handle_data(self, d):
        self.buf.append(d)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT, context=CTX) as r:
            return r.status, r.geturl(), r.read(700000).decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except Exception:
        return 0, url, ""


def scrub(e):
    e = e.strip().strip(".,;:'\"").lower()
    e = re.sub(r"^u003e", "", e)
    e = re.sub(r"subject.*$", "", e).strip()
    return e


def extract(text, domain):
    """Return emails on the site domain first, then free-mail. Placeholders dropped."""
    good, seen = [], set()
    for raw in EMAIL_RE.findall(text):
        e = scrub(raw)
        if not e or e in seen or PLACEHOLDER.search(e):
            continue
        # false positives like name@png.png / foo@2x.jpg
        tld = e.rsplit(".", 1)[-1]
        if len(tld) < 2 or tld.lower() in ("png", "jpg", "jpeg", "gif", "webp", "css", "js", "html", "svg", "ico"):
            continue
        seen.add(e)
        good.append(e)
    site = [e for e in good if e.split("@")[-1].removeprefix("www.") in domain or domain.endswith(e.split("@")[-1])]
    free = [e for e in good if e not in site]
    return site, free


def scan(row):
    domain = row["domain"]
    seeds = []
    if row.get("url"):
        seeds.append(row["url"])
    seeds += ["https://" + domain + p for p in CONTACT_PATHS]
    site_emails, free_emails = [], []
    pages = 0
    for u in seeds:
        if not u or pages >= 6:
            break
        st, final, t = fetch(u)
        if st != 200 or not t:
            continue
        pages += 1
        p = Text()
        try:
            p.feed(t)
        except Exception:
            continue
        s, f = extract(" ".join(p.buf) + " " + t, domain)
        site_emails += s
        free_emails += f
        if site_emails:
            break
    site_emails = list(dict.fromkeys(site_emails))
    free_emails = list(dict.fromkeys(free_emails))
    return {
        "domain": domain,
        "url": row.get("url") or "",
        "title": row.get("title") or "",
        "site_emails": site_emails[:3],
        "free_emails": [e for e in free_emails if e not in site_emails][:2],
        "pages_fetched": pages,
    }


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    rows = list(csv.DictReader(open(os.path.join(HERE, "prospects.csv"), encoding="utf-8")))
    rows = [r for r in rows if r.get("status") == "ok" and (r.get("onpage_signals") or "").strip()
            and r["domain"] != SELF]
    todo = [r for r in rows if not (r.get("emails") or "").strip()]
    if limit:
        todo = todo[:limit]
    print("need-email verified prospects:", len(todo))

    out = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for i, res in enumerate(ex.map(scan, todo), 1):
            out.append(res)
            if i % 25 == 0:
                print("  scanned", i, "found", sum(1 for o in out if o["site_emails"] or o["free_emails"]), flush=True)

    with open(os.path.join(HERE, "email_enrichment.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)

    hits = [o for o in out if o["site_emails"]]
    anyh = [o for o in out if o["site_emails"] or o["free_emails"]]
    print("scanned", len(out), "| found ANY", len(anyh), "| found SITE-DOMAIN", len(hits))
    for o in hits[:20]:
        print("  ", o["domain"], o["site_emails"])


if __name__ == "__main__":
    main()
