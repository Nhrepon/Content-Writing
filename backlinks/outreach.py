#!/usr/bin/env python3
"""
Daily backlink outreach — draft-first, rate-limited, dedup-tracked.

Modes:
  build            build outbox drafts for today's batch (no sending)
  send             send today's approved drafts via SMTP
  status           show pipeline state

State files:
  outreach_pool.json   candidate targets (domain, url, email, score, niches)
  outreach_state.json  sent log + suppressed addresses (never pitch twice)
  outbox/              one .eml draft per recipient, human-reviewable

Safety:
  - Nothing sends unless `send` is run explicitly after `build`.
  - Hard cap DAILY_CAP sends per calendar day (UTC).
  - Suppression list honoured: replied / bounced / unsubscribed never re-pitched.
  - Every mail carries a one-line opt-out.
  - Placeholder / mis-attributed addresses filtered at load.
"""
import csv
import json
import os
import re
import smtplib
import ssl
import sys
import time
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import formataddr, make_msgid

HERE = os.path.dirname(os.path.abspath(__file__))
POOL = os.path.join(HERE, "outreach_pool.json")
STATE = os.path.join(HERE, "outreach_state.json")
CONFIG = os.path.join(HERE, "wp_config.json")
OUTBOX = os.path.join(HERE, "outbox")

DAILY_CAP = 20
SENDER_NAME = "SmartLifeHubs"
SENDER_EMAIL = "admin@smartlifehubs.com"
SITE = "https://smartlifehubs.com"

# addresses that must never be used (placeholders / harvester mis-attributions)
EMAIL_DENY = re.compile(
    r"(^name@|^your@|^you@|@provider\.com$|@example\.|^info@gmail\.com$)", re.I
)


def load_state():
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as f:
            s = json.load(f)
    else:
        s = {}
    s.setdefault("sent", {})          # email -> {domain, date, subject, msgid}
    s.setdefault("suppressed", {})    # email -> reason
    s.setdefault("replied", {})       # email -> date
    s.setdefault("bounced", {})       # email -> date
    return s


def save_state(s):
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(s, f, indent=1, ensure_ascii=False)


def load_pool():
    with open(POOL, encoding="utf-8") as f:
        pool = json.load(f)
    out = []
    for p in pool:
        dom = (p.get("domain") or "").strip().lower()
        if not dom:
            continue
        if dom in ("google.com", "tech.eu", "smartlifehubs.com"):
            continue
        # Per-address filtering: the deny regex is anchored, so it must be
        # tested against each address separately, not the joined string.
        raw = (p.get("email") or "").strip().lower()
        good = []
        for a in split_addrs(raw):
            if not a or "@" not in a or EMAIL_DENY.search(a):
                continue
            # Reject mangled addresses: raw backslash-u escapes, or the
            # "u003e"-style leftovers after a botched JSON/HTML decode.
            if chr(92) + "u" in a or re.search(r"u00[0-9a-f]{2}", a, re.I):
                continue
            if not re.fullmatch(r"[A-Za-z0-9._+-]+@[A-Za-z0-9.-]+[A-Za-z]{2,}", a):
                continue
            good.append(a)
        if not good:
            continue
        # Dedupe and join with ", " -- a "; "-joined To header is invalid and
        # the SMTP server rejects it with "501 missing or malformed local part".
        em = ", ".join(dict.fromkeys(good))
        p["email"] = em
        p["domain"] = dom
        out.append(p)
    out.sort(key=lambda x: -int(x.get("score", 0)))
    return out


def split_addrs(value):
    """Pool/To fields may hold several addresses ("a@x.com; b@x.com").
    Return them lowercased and stripped so dedup works per-address."""
    if not value:
        return []
    return [a.strip().lower() for a in re.split(r"[;,]", str(value)) if a.strip()]


def seen_addresses(state):
    """Every address ever contacted, opted out, replied or bounced.

    state keys were historically written both as a single address and as the
    whole semicolon-joined To header, so expand both shapes.
    """
    out = set()
    for bucket in ("sent", "suppressed", "replied", "bounced"):
        for key in state.get(bucket, {}):
            out.update(split_addrs(key))
    return out


def eligible(pool, state):
    """Never re-pitch an address already in state.

    A pool entry is only eligible if NONE of its addresses have been handled
    before, and at least one address actually exists.
    """
    seen = seen_addresses(state)
    out = []
    for p in pool:
        addrs = split_addrs(p.get("email"))
        if not addrs:
            continue
        if any(a in seen for a in addrs):
            continue
        out.append(p)
    return out


def load_posts():
    """Return SLH posts as {title, link}; live fetch preferred, cache fallback."""
    cache = os.path.join(HERE, "slh_posts.json")
    if os.path.exists(cache):
        try:
            with open(cache, encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, list):
                out = []
                for p in d:
                    if not isinstance(p, dict):
                        continue
                    t = p.get("title")
                    if isinstance(t, dict):
                        t = t.get("rendered", "")
                    if t and p.get("link"):
                        out.append({"title": t, "link": p["link"]})
                if out:
                    return out
        except Exception:
            pass
    return []


NICHE_TOPIC = {
    "fitness": [
        "Best Adjustable Dumbbells for Small Home Gyms",
        "Best Resistance Bands for Injury Rehab",
        "Best Smart Scales for Tracking Body Composition",
        "Best Foam Rollers for Post-Workout Recovery",
    ],
    "smarthome": [
        "Best Smart Plugs for Energy Monitoring",
        "Best Robot Vacuums for Pet Hair",
        "Best Smart Thermostats for Renters",
        "Best Air Quality Monitors for Home Offices",
    ],
    "tech": [
        "Best Vertical Mice for Wrist Pain Relief",
        "Best Webcams for Video Calls Under $100",
        "Best Desk Mat Mouse Pads",
        "Best Noise-Cancelling Headphones for Remote Work",
    ],
    "pets": [
        "Best Automatic Chicken Coop Doors",
        "Best Heated Cat Houses for Outdoor Cats",
        "Best Dog Ramps for Beds and Cars",
        "Best Chew Toys for Aggressive Chewers",
    ],
}


def propose_topics(p, posts):
    """Pick 2 concrete article ideas for this site."""
    ideas = []
    for n in p.get("niches", []):
        ideas.extend(NICHE_TOPIC.get(n, []))
    # fall back to recent real SLH posts as proof-of-work links
    if len(ideas) < 2:
        for post in posts[:2]:
            ideas.append(post["title"])
    seen, uniq = set(), []
    for i in ideas:
        if i.lower() not in seen:
            seen.add(i.lower())
            uniq.append(i)
    return uniq[:2]


def find_post_link(title, posts):
    """Match a proposed topic back to a live SLH URL if one exists."""
    key = re.sub(r"[^a-z0-9 ]", "", title.lower())
    words = [w for w in key.split() if len(w) > 3][:4]
    if not words:
        return None
    best, score = None, 0
    for post in posts:
        t = re.sub(r"[^a-z0-9 ]", "", post["title"].lower())
        s = sum(1 for w in words if w in t)
        if s > score:
            best, score = post["link"], s
    return best if score >= 2 else None


def build_email(p, posts):
    topics = propose_topics(p, posts)
    dom = p["domain"]
    niche = (p.get("niches") or ["general"])[0]

    lines = [
        f"Hi {dom} team,",
        "",
        f"I run SmartLifeHubs ({SITE.replace('https://', '')}), a review site covering "
        f"{niche} gear and home tech. I've been reading your guest post guidelines and "
        f"think your audience overlaps well with ours.",
        "",
        "I'd like to contribute an original article. Two ideas:",
    ]
    for i, t in enumerate(topics, 1):
        link = find_post_link(t, posts)
        lines.append(f"  {i}. {t}" + (f"  (closest existing piece: {link})" if link else ""))
    lines += [
        "",
        "Both would be 1,200-1,800 words, written for your readers, with one contextual "
        f"link back to SmartLifeHubs. Happy to adjust topics to whatever fits your calendar.",
        "",
        "Do you accept outside contributions at the moment?",
        "",
        "Thanks,",
        SENDER_NAME,
        SITE,
        "",
        "---",
        f"If you'd rather not hear from us, reply with \"stop\" and we'll remove you immediately.",
    ]

    subject = f"Guest post pitch for {dom}: {topics[0]}" if topics else f"Guest post pitch for {dom}"

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = formataddr((SENDER_NAME, SENDER_EMAIL))
    msg["To"] = p["email"]
    msg["Message-ID"] = make_msgid(domain="smartlifehubs.com")
    msg["List-Unsubscribe"] = f"<mailto:{SENDER_EMAIL}?subject=unsubscribe>"
    msg.set_content("\n".join(lines))
    return msg, subject


def cmd_build():
    pool = load_pool()
    state = load_state()
    posts = load_posts()
    cands = eligible(pool, state)

    done_today = sum(
        1 for v in state["sent"].values()
        if v.get("date") == datetime.now(timezone.utc).strftime("%Y-%m-%d")
    )
    room = max(0, DAILY_CAP - done_today)
    batch = cands[:room]

    os.makedirs(OUTBOX, exist_ok=True)
    if not batch:
        print(f"Nothing to draft. sent={len(state['sent'])} eligible={len(cands)} room={room}")
        return

    for p in batch:
        msg, subject = build_email(p, posts)
        fn = os.path.join(OUTBOX, f"{p['domain']}.eml")
        with open(fn, "wb") as f:
            f.write(bytes(msg))
        print(f"  draft: {p['domain']:<30} -> {p['email']:<38} score={p['score']}")

    print(f"\n{len(batch)} draft(s) in {OUTBOX}")
    print(f"daily sent so far: {done_today}/{DAILY_CAP}")
    print("review the .eml files, then run: python outreach.py send")


def cmd_send():
    state = load_state()
    if not os.path.isdir(OUTBOX):
        print("no outbox/ — run `build` first")
        return

    files = sorted(f for f in os.listdir(OUTBOX) if f.endswith(".eml"))
    if not files:
        print("outbox empty — nothing to send")
        return

    done_today = sum(
        1 for v in state["sent"].values()
        if v.get("date") == datetime.now(timezone.utc).strftime("%Y-%m-%d")
    )
    room = max(0, DAILY_CAP - done_today)
    if room == 0:
        print(f"daily cap reached ({done_today}/{DAILY_CAP}) — nothing sent")
        return

    with open(CONFIG, encoding="utf-8") as f:
        cfg = json.load(f)[1]
    host = cfg["server"].replace("https://", "").split(":")[0]
    port = int(cfg["smtp"])

    sent_now = 0
    try:
        srv = smtplib.SMTP_SSL(host, port, context=ssl.create_default_context(), timeout=30)
        srv.login(cfg["email"], cfg["password"])
    except Exception as e:
        print(f"SMTP login failed: {type(e).__name__}: {e}")
        return

    for fn in files:
        if sent_now >= room:
            print(f"daily cap reached mid-batch — stopping")
            break
        path = os.path.join(OUTBOX, fn)
        with open(path, "rb") as f:
            msg = __import__("email").message_from_bytes(f.read())
        to = msg["To"]
        seen = seen_addresses(state)
        dupes = [a for a in split_addrs(to) if a in seen]
        if dupes:
            print(f"  skip (already handled): {to}")
            os.remove(path)
            continue
        try:
            srv.send_message(msg)
        except Exception as e:
            print(f"  FAIL {to}: {type(e).__name__}: {e}")
            continue
        primary = split_addrs(to)[0] if split_addrs(to) else to
        state["sent"].setdefault(primary, {
            "domain": fn[:-4],
            "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "subject": msg["Subject"],
            "msgid": msg["Message-ID"],
        })
        state["sent"][to] = {
            "domain": fn[:-4],
            "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "subject": msg["Subject"],
            "msgid": msg["Message-ID"],
        }
        sent_now += 1
        print(f"  sent -> {to}  ({msg['Subject'][:55]})")
        os.remove(path)
        save_state(state)
        time.sleep(8)

    srv.quit()
    save_state(state)
    print(f"\n{sent_now} sent. total lifetime: {len(state['sent'])}")


def cmd_status():
    pool = load_pool()
    state = load_state()
    cands = eligible(pool, state)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    done_today = sum(1 for v in state["sent"].values() if v.get("date") == today)
    ob = len([f for f in os.listdir(OUTBOX) if f.endswith(".eml")]) if os.path.isdir(OUTBOX) else 0
    print(f"pool (usable):       {len(pool)}")
    print(f"eligible (unsent):   {len(cands)}")
    print(f"sent lifetime:       {len(state['sent'])}")
    print(f"sent today:          {done_today}/{DAILY_CAP}")
    print(f"drafts in outbox:    {ob}")
    print(f"suppressed:          {len(state['suppressed'])}")
    print(f"replied:             {len(state['replied'])}")
    print(f"bounced:             {len(state['bounced'])}")
    print("\nnext eligible:")
    for p in cands[:8]:
        print(f"  {p['score']:>4}  {p['domain']:<30} {p['email']}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    {"build": cmd_build, "send": cmd_send, "status": cmd_status}.get(cmd, cmd_status)()
