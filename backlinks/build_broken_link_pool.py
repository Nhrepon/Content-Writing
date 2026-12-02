#!/usr/bin/env python3
"""Build a BROAD pool for broken-link outreach, separate from the cold-pitch pool.

Why two pools: the strict pool (outreach_pool.json) is niche-gated because a cold
guest-post pitch to an off-niche site wastes sender reputation. Broken-link outreach
is different -- relevance is proven per-link by the anchor text, and a general tech or
lifestyle blog is a perfectly good place to offer a replacement for a dead fitness link.

So this builds broken_link_pool.json: every verified prospect with a usable email, with
a relevance TIER instead of a hard in/out gate.

  tier 1  fitness / health / workout / exercise  -> best
  tier 2  gadgets / smarthome / tech / home / eco -> good
  tier 3  general blogs, no niche signal        -> usable, anchor text must match

Also fixes the u003e HTML-entity prefix artefact (u003eursuperbteam@gmail.com).
"""
import csv, json, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
SELF = "smartlifehubs.com"

TIER = [
    (1, re.compile(r"\b(fitness|workout|exercise|gym|training|muscle|weight ?loss|squat|running|cardio"
                   r"|yoga|home ?gym|dumbbell|bench ?press|plank|hiit|calorie|protein|posture|flexibility"
                   r"|endurance|wellness|nutrition|diet|fitness)", re.I)),
    (2, re.compile(r"\b(gadget|tech|device|earbuds|headphone|laptop|monitor|keyboard|mouse|phone"
                   r"|smartwatch|charger|power ?bank|cable|speaker|smart ?home|home ?automation|thermostat"
                   r"|doorbell|iot|eco|sustainab|solar|recycl|home|kitchen|appliance|cleaning|outdoor)", re.I)),
    # tier 3 = anything else that verified as accepting contributions
]

PLACEHOLDER = re.compile(
    r"(^name@|^your@|^you@|@provider\.com$|@example\.|@sentry\.io$|@wixpress\.com$|@domain\.com"
    r"|your-?email|test@|@email\.com$|noreply|no-?reply|donotreply|abuse@|postmaster"
    r"|^support@|^sales@|^pr@|^info@gmail\.com$)", re.I)
FREE = re.compile(r"@(gmail|yahoo|hotmail|outlook|mail|aol|proton(mail)?|gmx)\.", re.I)


def clean(e):
    e = (e or "").strip().strip(".,;:'\"<>").lower()
    e = re.sub(r"^u003e", "", e)           # HTML entity artefact
    e = re.sub(r"^\\u003e", "", e)
    return e


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, "prospects.csv"), encoding="utf-8")))
    rows = [r for r in rows if r.get("status") == "ok" and (r.get("onpage_signals") or "").strip()]
    try:
        enr = {e["domain"]: e for e in json.load(open(os.path.join(HERE, "email_enrichment.json"), encoding="utf-8"))}
    except FileNotFoundError:
        enr = {}

    # owner-network guard
    owner = collections.Counter()
    prelim = []
    for r in rows:
        d = (r.get("domain") or "").strip().lower()
        if not d or d == SELF:
            continue
        emails = [clean(e) for e in (r.get("emails") or "").split(",") if e.strip()]
        emails = [e for e in emails if e and not PLACEHOLDER.search(e)]
        e2 = enr.get(d, {})
        if not emails:
            emails = [clean(x) for x in (e2.get("site_emails", []) + e2.get("free_emails", []))]
        emails = [e for e in emails if e and not PLACEHOLDER.search(e)]
        if not emails:
            continue
        site = [e for e in emails if e.split("@")[-1].removeprefix("www.") in d.removeprefix("www.")]
        prelim.append((r, d, site or emails))
        for e in emails:
            owner[e] += 1
    network = {e for e, n in owner.items() if n > 1}

    pool, drops = [], collections.Counter()
    for r, d, emails in prelim:
        if any(e in network for e in emails):
            drops["owner network"] += 1
            continue
        hay = " ".join([d, r.get("title") or "", r.get("onpage_signals") or ""])
        tier = 3
        for t, rx in TIER:
            if rx.search(hay):
                tier = t
                break
        try:
            score = int(float(r.get("score") or 0))
        except ValueError:
            score = 0
        site = [e for e in emails if not FREE.search(e)]
        chosen = (site or emails)[0]
        pool.append({
            "domain": d, "url": r.get("url") or "", "title": r.get("title") or "",
            "email": chosen, "all_emails": emails[:3], "score": score, "tier": tier,
            "signals": (r.get("onpage_signals") or "")[:200],
        })

    pool.sort(key=lambda p: (p["tier"], 0 if not FREE.search(p["email"]) else 1, -p["score"]))
    json.dump(pool, open(os.path.join(HERE, "broken_link_pool.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    print("broken_link_pool.json:", len(pool), "| dropped:", dict(drops))
    print("tiers:", collections.Counter(p["tier"] for p in pool).most_common())
    for t in (1, 2, 3):
        sub = [p for p in pool if p["tier"] == t][:6]
        print(" tier", t, "->", ", ".join(p["domain"] for p in sub))


if __name__ == "__main__":
    main()
