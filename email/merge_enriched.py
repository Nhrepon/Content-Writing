#!/usr/bin/env python3
"""Merge enrich_emails.py results into outreach_pool.json, then re-apply the filter.

Run order:  enrich_emails.py  ->  merge_enriched.py  ->  broken_link_outreach_v2.py
Enrichment adds emails to prospects that prospects.csv had as email-less, which
roughly triples the pool width. Re-applies the same placeholder/owner-network/
niche gate so nothing unsafe enters the pool.
"""
import csv, json, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
SELF = "smartlifehubs.com"

NICHE = {k: re.compile(v, re.I) for k, v in {
    "fitness": r"\b(fitness|workout|exercise|gym|training|muscle|weight ?loss|squat|running|cardio|yoga|home ?gym|dumbbell|bench press|plank|hiit|calorie|protein|posture|flexibility|endurance)\b",
    "smarthome": r"\b(smart ?home|home ?automation|thermostat|security ?camera|doorbell|sensor|iot|matter|thread|alexa|homekit|google ?home|smart ?speaker)\b",
    "gadgets": r"\b(gadget|tech|device|earbuds|headphone|laptop|monitor|keyboard|mouse|phone|smartwatch|charger|power ?bank|cable|speaker|console|drone)\b",
    "pet": r"\b(pet|dog|cat|puppy|kitten|aquarium|fish ?tank|reptile|bearded ?dragon|bird|leash|whistle|litter)\b",
    "eco": r"\b(eco|sustainab|green|solar|recycl|energy ?efficien|zero ?waste|compost|renewable)\b",
    "health": r"\b(health|wellness|nutrition|diet|sleep|hydration|massage|posture|ergonomic|mobility|rehab|pain)\b",
    "home": r"\b(home|kitchen|appliance|cleaning|organization|bedroom|bathroom|lawn|garden|outdoor|patio)\b",
}.items()}

PLACEHOLDER = re.compile(
    r"(^name@|^your@|^you@|@provider\.com$|@example\.|^info@gmail\.com$|@sentry\.io$|@wixpress\.com$"
    r"|@domain\.com|your-?email|test@|@email\.com$|noreply|no-?reply|donotreply|abuse@|postmaster|"
    r"@(creately|promo|storychief|coschedule|rankwatch)\.com$)", re.I)
FREE = re.compile(r"@(gmail|yahoo|hotmail|outlook|mail|aol|proton(mail)?|gmx)\.", re.I)


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, "prospects.csv"), encoding="utf-8")))
    rows = [r for r in rows if r.get("status") == "ok" and (r.get("onpage_signals") or "").strip()]
    enr = {e["domain"]: e for e in json.load(open(os.path.join(HERE, "email_enrichment.json"), encoding="utf-8"))}

    # owner-network count across the FINAL email set (csv emails + enriched)
    owner = collections.Counter()
    for r in rows:
        d = r["domain"].lower()
        emails = [e.strip().lower() for e in (r.get("emails") or "").split(",") if e.strip()]
        emails = [e for e in emails if e and not PLACEHOLDER.search(e)]
        if not emails:
            e2 = enr.get(d, {})
            emails = list(e2.get("site_emails") or []) + list(e2.get("free_emails") or [])
        for e in emails:
            owner[e] += 1
    network = {e for e, n in owner.items() if n > 1}

    pool, drops = [], collections.Counter()
    for r in rows:
        d = (r.get("domain") or "").strip().lower()
        if not d or d == SELF:
            continue
        emails = [e.strip().lower() for e in (r.get("emails") or "").split(",") if e.strip()]
        site_email = [e for e in emails if e and not PLACEHOLDER.search(e) and
                      e.split("@")[-1].removeprefix("www.") in d.removeprefix("www.")]
        free_email = [e for e in emails if e and not PLACEHOLDER.search(e) and e not in site_email]
        e2 = enr.get(d, {})
        en_site = [e for e in e2.get("site_emails", []) if not PLACEHOLDER.search(e)]
        en_free = [e for e in e2.get("free_emails", []) if not PLACEHOLDER.search(e)]
        if not site_email:
            site_email = en_site
        if not free_email:
            free_email = en_free
        chosen_pool = site_email + free_email
        if not chosen_pool:
            drops["no email (enrich failed)"] += 1
            continue
        if any(e in network for e in chosen_pool):
            drops["owner network"] += 1
            continue
        hay = " ".join([d, r.get("title") or "", r.get("onpage_signals") or ""])
        niches = sorted(k for k, rx in NICHE.items() if rx.search(hay))
        if not niches:
            drops["off-niche"] += 1
            continue
        try:
            score = int(float(r.get("score") or 0))
        except ValueError:
            score = 0
        primary = (site_email or free_email)[0]
        pool.append({
            "domain": d, "url": r.get("url") or "", "title": r.get("title") or "",
            "email": primary, "all_emails": (site_email + free_email)[:3],
            "score": score, "niches": niches, "signals": (r.get("onpage_signals") or "")[:200],
            "enriched": bool(en_site and not any(e for e in emails)),
        })

    for p in pool:
        p["_k"] = (-len(p["niches"]), 0 if FREE.search(p["email"]) else 1, -p["score"])
    pool.sort(key=lambda p: p["_k"])
    for p in pool:
        p.pop("_k")
    out = pool[:150]
    json.dump(out, open(os.path.join(HERE, "outreach_pool.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)

    print("pool:", len(out), "(from", len(pool), "eligible)")
    print("dropped:", dict(drops))
    print("niches:", collections.Counter(n for p in out for n in p["niches"]).most_common())
    print("enriched-sourced:", sum(1 for p in out if p["enriched"]))
    for p in out[:15]:
        print("  %-28s %-34s %s" % (p["domain"], p["email"], p["niches"]))


if __name__ == "__main__":
    main()
