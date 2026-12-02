#!/usr/bin/env python3
"""Rebuild outreach_pool.json from the full verified prospect list (prospects.csv).

The pool had shrunk to 25 entries, which starved broken_link_outreach.py.
Applies the skill's 5-step filter:
  1. drop placeholder emails
  2. drop harvester mis-attributions (email domain != site domain, gmail-heavy)
  3. drop owner-networks (same email on 2+ domains)
  4. niche-relevance gate (word-boundary regexes)
  5. cap at a workable size, best signals first
"""
import csv, json, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
SELF = "smartlifehubs.com"

# word-boundary regexes -- NOT naive substring (education matched Pet Care before)
NICHE = {
    "fitness": r"\b(fitness|workout|exercise|gym|training|muscle|weight ?loss|squat|running|cardio|yoga|home ?gym|dumbbell|bench press|plank|hiit|calorie|protein|posture|flexibility|endurance)\b",
    "smarthome": r"\b(smart ?home|home ?automation|thermostat|security ?camera|doorbell|sensor|iot|matter|thread|alexa|homekit|google ?home|smart ?speaker|lighting|thermostat)\b",
    "gadgets": r"\b(gadget|tech|device|earbuds|headphone|laptop|monitor|keyboard|mouse|phone|smartwatch|charger|power ?bank|cable|speaker|console|drone)\b",
    "pet": r"\b(pet|dog|cat|puppy|kitten|aquarium|fish ?tank|reptile|bearded ?dragon|bird|leash|whistle|litter)\b",
    "eco": r"\b(eco|sustainab|green|solar|recycl|energy ?efficien|zero ?waste|compost|renewable)\b",
    "health": r"\b(health|wellness|nutrition|diet|sleep|hydration|massage|posture|ergonomic|mobility|rehab|pain)\b",
    "home": r"\b(home|kitchen|appliance|cleaning|organization|bedroom|bathroom|lawn|garden|outdoor|patio)\b",
}
NICHE = {k: re.compile(v, re.I) for k, v in NICHE.items()}

PLACEHOLDER = re.compile(
    r"(^name@|^your@|^you@|@provider\.com$|@example\.|^info@gmail\.com$|@sentry\.io$|@wixpress\.com$|your-?email|test@|@domain\.com)",
    re.I,
)
FREE_MAIL = re.compile(r"@(gmail|yahoo|hotmail|outlook|mail|aol|proton(mail)?|gmx)\.", re.I)


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, "prospects.csv"), encoding="utf-8")))
    rows = [r for r in rows if r.get("status") == "ok" and (r.get("onpage_signals") or "").strip()]
    print("verified+signals:", len(rows))

    # collect emails, count owners
    email_owner = collections.Counter()
    for r in rows:
        for e in (r.get("emails") or "").split(","):
            e = e.strip().lower()
            if e and not PLACEHOLDER.search(e):
                email_owner[e] += 1
    owner_network = {e for e, n in email_owner.items() if n > 1}

    pool, dropped = [], collections.Counter()
    for r in rows:
        domain = (r.get("domain") or "").strip().lower()
        if not domain or domain == SELF:
            dropped["self/blank"] += 1
            continue
        emails = list(dict.fromkeys(
            e.strip().lower() for e in re.split(r"[;,]", r.get("emails") or "") if e.strip()
        ))
        good = [e for e in emails if e and not PLACEHOLDER.search(e)]
        if not good:
            dropped["no usable email"] += 1
            continue
        # step 2: mis-attribution -- if every email is free-mail AND none shares the site domain, suspect a scrape artefact
        site_email = [e for e in good if e.split("@")[-1].endswith(domain) or domain.endswith(e.split("@")[-1].removeprefix("www."))]
        if not site_email and all(FREE_MAIL.search(e) for e in good) and len(good) > 1:
            dropped["all free-mail, no site match"] += 1
            continue
        chosen = site_email or good
        if any(e in owner_network for e in chosen):
            dropped["owner network"] += 1
            continue
        # step 4: niche gate
        hay = " ".join([domain, r.get("title") or "", r.get("onpage_signals") or ""])
        niches = sorted(k for k, rx in NICHE.items() if rx.search(hay))
        if not niches:
            dropped["off-niche"] += 1
            continue
        try:
            score = int(float(r.get("score") or 0))
        except ValueError:
            score = 0
        pool.append({
            "domain": domain,
            "url": r.get("url") or "",
            "title": r.get("title") or "",
            "email": chosen[0],
            "all_emails": chosen[:3],
            "score": score,
            "niches": niches,
            "signals": (r.get("onpage_signals") or "")[:200],
        })

    # rank: on-niche overlap + real score, prefer site-domain emails
    for p in pool:
        p["_site_email"] = 1 if not FREE_MAIL.search(p["email"]) else 0
        p["_n"] = len(p["niches"])
    pool.sort(key=lambda p: (-p["_n"], -p["_site_email"], -p["score"]))

    out = pool[:120]
    for p in out:
        p.pop("_site_email", None)
        p.pop("_n", None)

    with open(os.path.join(HERE, "outreach_pool.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)

    print("pool written:", len(out), "of eligible", len(pool))
    print("dropped:", dict(dropped))
    print(collections.Counter(n for p in out for n in p["niches"]).most_common())
    for p in out[:12]:
        print(" ", p["domain"], "|", p["email"], "|", p["niches"], "| score", p["score"])


if __name__ == "__main__":
    main()
