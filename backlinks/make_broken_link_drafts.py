#!/usr/bin/env python3
"""Generate review-ready .eml drafts from broken_link_qualified.json.

Only writes drafts. NEVER sends. Prints a human review table so each one can be
judged before it goes anywhere near SMTP.
"""
import json, os, re
from email.message import EmailMessage
from email.utils import formataddr, make_msgid
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
Q = os.path.join(HERE, "broken_link_qualified.json")
OUTBOX = os.path.join(HERE, "broken_link_outbox")
SENDER, SENDER_EMAIL = "SmartLifeHubs", "admin@smartlifehubs.com"
SITE = "https://smartlifehubs.com"


def host_of(domain_or_url):
    """The pool stores BARE domains, so urlsplit().netloc is ''. Prefix a scheme."""
    d = (domain_or_url or "").strip()
    if not d:
        return "your site"
    if "//" not in d:
        d = "https://" + d
    try:
        return urllib.parse.urlsplit(d).netloc or d
    except Exception:
        return d


def build(item):
    site = host_of(item["site"])
    post = item["post"]
    m = EmailMessage()
    m["Subject"] = f"Broken link on {site}: \"{item['anchor'][:70]}\""
    m["From"] = formataddr((SENDER, SENDER_EMAIL))
    m["To"] = item["email"]
    m["Message-ID"] = make_msgid(domain="smartlifehubs.com")
    m["List-Unsubscribe"] = f"<mailto:{SENDER_EMAIL}?subject=unsubscribe>"
    m.set_content(f"""Hi {site} team,

I was reading this page on your site:

{item['page']}

and the link labelled "{item['anchor']}" is dead -- it returned
{item['status']} when I followed it.

If it was meant to point to a guide on the same subject, here is a current one
you may be able to use instead:

{post['title']}
{post['link']}

If you'd prefer a different source, or that link was meant to go somewhere else
entirely, just ignore this -- no problem at all.

Thanks for your time,
{SENDER}
{SITE}

---
If you would rather not hear from us, reply "stop" and we'll remove you.
""")
    return m


def main():
    q = json.load(open(Q, encoding="utf-8"))
    os.makedirs(OUTBOX, exist_ok=True)
    print("qualified findings:", len(q))
    for i, item in enumerate(q, 1):
        fn = os.path.join(OUTBOX, f"BL_{item['site'].replace('.', '_')}_{i:02d}.eml")
        with open(fn, "wb") as f:
            f.write(bytes(build(item)))
        print()
        print("  [%d] site   : %s (tier %s)" % (i, item["site"], item["tier"]))
        print("      anchor : %s" % item["anchor"])
        print("      dead   : %s  (HTTP %s)" % (item["broken"][:80], item["status"]))
        print("      on page: %s" % item["page"][:95])
        print("      offer  : %s" % item["post"]["title"])
        print("      to     : %s" % item["email"])
        print("      match  : %d topic words -> %s" % (item["match_score"], os.path.basename(fn)))
    print()
    print("drafts written to", OUTBOX)
    print("REVIEW EACH ONE BEFORE SENDING. NO EMAIL SENT.")


if __name__ == "__main__":
    main()
