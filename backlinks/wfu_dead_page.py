#!/usr/bin/env python3
"""Find verified prospects whose OWN "write for us" / contributor page is dead.

Why this is a good angle: a prospect in prospects.csv was VERIFIED as accepting guest
posts, which means their write-for-us page was live at harvest time. If that page 404s
now, either the site is dead, they closed the programme, or it moved without a redirect.
All three are legitimate reasons to email them:

  - site moved the page  -> a fresh pitch to the new address often lands
  - programme closed     -> occasionally they reopened with no announcement
  - their best link target is broken, which is a genuine courtesy

This is a much smaller, higher-signal list than general broken-link building, and it
competes against nobody, because almost nobody checks these.

NEVER sends email. Writes .eml drafts to broken_link_outbox/ for manual review.
"""
import concurrent.futures, hashlib, json, os, re, ssl, time
import urllib.error, urllib.parse, urllib.request
from email.message import EmailMessage
from email.utils import formataddr, make_msgid

HERE = os.path.dirname(os.path.abspath(__file__))
OUTBOX = os.path.join(HERE, "broken_link_outbox")
STATE = os.path.join(HERE, "wfu_state.json")
SITE = "https://smartlifehubs.com"
SENDER = "SmartLifeHubs"
SENDER_EMAIL = "admin@smartlifehubs.com"
TIMEOUT = 12
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
CTX = ssl.create_default_context()

# Candidate paths, most specific first.
PATHS = ["/write-for-us", "/write-for-us/", "/writeforus", "/guest-post", "/contribute",
         "/contributor", "/editorial", "/author", "/submit-article", "/submit-post"]


def fetch_status(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT, context=CTX) as r:
            return r.status, r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, url
    except Exception:
        return 0, url


def check(entry):
    """Return the entry with wfu_status set. Stops at the first live path."""
    domain = entry["domain"]
    urls = []
    if entry.get("url"):
        urls.append(entry["url"])
    urls += ["https://" + domain + p for p in PATHS]
    tried, live = [], None
    for u in urls:
        s, final = fetch_status(u)
        tried.append({"url": u, "status": s, "final": final})
        if s == 200:
            live = final
            break
    return {"domain": domain, "tried": tried, "live": live,
            "dead": live is None, "last_status": tried[-1]["status"] if tried else 0}


def main():
    pool = json.load(open(os.path.join(HERE, "broken_link_pool.json"), encoding="utf-8"))
    state = {}
    if os.path.exists(STATE):
        state = json.load(open(STATE, encoding="utf-8"))

    todo = [p for p in pool if p["domain"] not in state]
    print("checking", len(todo), "of", len(pool), "prospects for a live write-for-us page")

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for i, r in enumerate(ex.map(check, todo), 1):
            results.append(r)
            state[r["domain"]] = {"live": r["live"], "dead": r["dead"], "checked_at":
                                  time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            if i % 40 == 0:
                dead = sum(1 for v in state.values() if v.get("dead"))
                print("  checked", i, "| dead so far", dead, flush=True)

    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1, ensure_ascii=False)

    dead = [r for r in results if r["dead"]]
    print("newly checked:", len(results), "| dead WFU pages:", len(dead))

    by_domain = {p["domain"]: p for p in pool}
    os.makedirs(OUTBOX, exist_ok=True)
    written = 0
    for r in dead:
        entry = by_domain.get(r["domain"], {})
        email = entry.get("email")
        if not email or "@" not in email or "," in email:
            continue
        # skip obvious link-selling directories -- pitching them is a waste
        if re.search(r"(writeforus|write-for-us|blogger|submit|contribut|guestpost|listicle)", r["domain"], re.I):
            continue
        if entry.get("tier", 3) == 3 and not entry.get("score", 0) >= 30:
            continue
        key = hashlib.sha256(("wfu" + r["domain"]).encode()).hexdigest()[:16]
        fn = os.path.join(OUTBOX, f"WFU_{r['domain'].replace('.', '_')}_{key}.eml")
        with open(fn, "wb") as fh:
            fh.write(bytes(build(r, entry, email)))
        written += 1
        print("  draft:", r["domain"], "->", email, "| last status", r["last_status"])
    print("drafts written:", written, "->", OUTBOX)
    print("NO EMAIL SENT. Review drafts before sending.")


def build(r, entry, email):
    msg = EmailMessage()
    msg["Subject"] = f"Your write-for-us page looks broken on {r['domain']}"
    msg["From"] = formataddr((SENDER, SENDER_EMAIL))
    msg["To"] = email
    msg["Message-ID"] = make_msgid(domain="smartlifehubs.com")
    msg["List-Unsubscribe"] = f"<mailto:{SENDER_EMAIL}?subject=unsubscribe>"
    msg.set_content(f"""Hi {r['domain']} team,

I was looking for your contributor page and couldn't reach it. I tried the usual
paths and none of them resolved:

{chr(10).join('  - ' + t['url'] + (' (ok)' if t['status'] == 200 else ' (HTTP ' + str(t['status']) + ')') for t in r['tried'][:6])}

This may well have just moved -- if it has, could you let me know the current URL?

I write for SmartLifeHubs ({SITE}), covering home gym equipment, fitness gadgets and
smart home tech, with 600-odd published guides. If the page is live somewhere else
or you accept pitches by email, I'm glad to send a topic list and a couple of
relevant post links.

Either way, worth knowing your own inbound link is dead -- it's a small thing that
costs you visitors.

Thanks,
{SENDER}

---
If you would rather not hear from us, reply "stop" and we'll remove you.
""")
    return msg


if __name__ == "__main__":
    main()
