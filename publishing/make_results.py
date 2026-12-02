#!/usr/bin/env python3
"""Generate results.md from prospects_state.json + prospects_raw.csv."""
import csv
import json
import re

HERE = "C:/Users/NHRepon/Desktop/content"
state = json.load(open(HERE + "/prospects_state.json", encoding="utf-8"))
cands = state["candidates"]

rows = list(csv.DictReader(open(HERE + "/prospects_raw.csv", encoding="utf-8")))

# ---- counts straight from the state file (source of truth) ----
pending = [d for d, c in cands.items() if c.get("verified") is None]
errors = [d for d, c in cands.items()
          if c.get("verified") and c["verified"].get("status", "").startswith("error")]
verified_rows = [r for r in rows if r["status"] == "ok" and r["onpage_signals"]]
with_email = [r for r in verified_rows if r["emails"]]

# Never show these as prospects (web 2.0 / email providers / false positives).
EXCLUDE = {"blogspot.com", "blogger.com", "wordpress.com", "live.com",
           "outlook.com", "hotmail.com", "yahoo.com", "gmail.com",
           "wixsite.com", "weebly.com", "yolasite.com", "google.com"}
verified_rows = [r for r in verified_rows if r["domain"] not in EXCLUDE]
with_email = [r for r in verified_rows if r["emails"]]

# ---- niche classifier (word boundaries, plurals handled) ----
# Word-boundary niche classifier. Regexes are anchored on the domain + URL
# path (more reliable than scraped page titles), then fall back to the title.
RULES = [
    ("Fitness & Exercise",
     r"\b(fitness|fit|workout|workouts|exercise|exercises|gym|gyms|strength|"
     r"weights?|weightloss|weight-?loss|kettlebells?|pelvic|cardio|hiit|"
     r"yoga|barbells?|dumbbells?|treadmills?|muscle|muscles|bodybuilding|"
     r"abs?|chest|legs?|arms?|core|hiit|crossfit|calisthenics)\b"),
    ("Health & Wellness",
     r"\b(health|healthcare|wellness|well-?being|sleep|sleeping|nutrition|"
     r"diets?|dietary|recovery|massage|therapy|mental|immune|medical|"
     r"clinic|clinics|nursing|nurse|medicine|disease|doctor|doctors|"
     r"healing|remedies?|organic|naturopath|holistic)\b"),
    ("Gadgets & Tech",
     r"\b(smartphones?|tech|technologies?|technology|gadget|gadgets|"
     r"electronics?|gears?|wearables?|devices?|softwares?|apps?|computing|"
     r"computers?|laptops?|phones?|tablets?|webcams?|ai|iot|robots?|robots?|"
     r"drones?|gaming|digital|programs?|programming|developers?|coding|"
     r"softwares?|saas|cloud|cyber|data|webs?|ux|ui)\b"),
    ("Smart Home & Security",
     r"\b(smarthome|smart-?home|smarthomes|security|cameras?|automations?|"
     r"sensors?|locks?|thermostats?|lighting|doorbells?|alarms?|"
     r"surveillance|cctv|smartwatches?|home-?automation)\b"),
    ("Pet Care",
     r"\b(pets?|dogs?|dog|cats?|animals?|puppies?|kittens?|feline|canine|"
     r"veterinary|vets?|petcare|pup|pups)\b"),
    ("Home & Kitchen",
     r"\b(kitchens?|kitchenware|homes?|home|cooking|cookware|cookers?|coffee|"
     r"coffees?|garden|gardens?|gardening|eco|eco-?friendly|green|cleaning|"
     r"cleaners?|appliances?|furniture|decor|interiors?|backyard|backyards?|"
     r"outdoors?|house|household|real-?estate|realty|property|properties)\b"),
    ("Beauty & Skincare",
     r"\b(beauty|beautiful|skins?|skincare|haircare|hairs?|hair|cosmetics?|"
     r"makeup|salons?|spas?|fragrance|fragrances|scents?|nails?|lotions?|"
     r"creams?|oils?|aromatherapy)\b"),
    ("Lifestyle & General",
     r"\b(lifestyle|lives?|life|travels?|travelling|traveling|parents?|"
     r"parenting|baby|babies|kids?|children|child|seniors?|aging|aging|"
     r"self-?improvements?|selfhelp|self-?help|hacks?|family|families|"
     r"outdoor|camping|camps?|hiking|hikes?|cycling|cycling|bikes?|"
     r"cycling|cars?|auto|autos?|vehicles?|money|finance|finances?|"
     r"careers?|jobs?|works?|working|business|businesses|education|"
     r"learning|students?|school|schools?|college|colleges?|courses?|"
     r"teachers?|teach|writing|writers?|author|authors?|blog|blogs?|"
     r"blogging|content|marketing|seo)\b"),
]
COMPILED = [(name, re.compile(rx, re.I)) for name, rx in RULES]


def niche_of(url, title):
    t = (url + " " + title)
    for name, rx in COMPILED:
        if rx.search(t):
            return name
    return "Other (generic / multi-niche)"


def esc(s):
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()


def clean_email(cell):
    """First email in the cell, trimmed of scrape artefacts."""
    if not cell:
        return ""
    first = cell.split(";")[0].strip().lower()
    first = re.sub(r"^u003e", "", first)
    first = re.sub(r"(subject|mailto:|<.*?>)", "", first)
    first = first.strip("<> .,")
    return first


# ---- duplicate-email detection (same email across domains = one owner) ----
email_map = {}
for r in with_email:
    e = clean_email(r["emails"])
    if e:
        email_map.setdefault(e, []).append(r["domain"])
shared = {e: ds for e, ds in email_map.items() if len(ds) > 1}

# ---- tiers ----
tier1 = sorted([r for r in with_email if int(r["score"] or 0) >= 40],
               key=lambda r: -int(r["score"] or 0))
tier2 = sorted([r for r in with_email if int(r["score"] or 0) < 40],
               key=lambda r: -int(r["score"] or 0))
tier3 = sorted([r for r in verified_rows if not r["emails"]],
               key=lambda r: -int(r["score"] or 0))

# niche counts
ncounts = {}
for r in verified_rows:
    n = niche_of(r["url"], r["title"])
    ncounts[n] = ncounts.get(n, 0) + 1

out = []
a = out.append

a("# SmartLifeHubs Backlink Prospects - Results")
a("")
a(f"**{len(verified_rows)} verified prospects** ready for outreach "
  f"({len(with_email)} with a contact email on the page), from "
  f"{len(rows)} candidate domains harvested.")
a("")
a("## Summary")
a("")
a("| Metric | Value |")
a("|---|---|")
a(f"| Candidate domains harvested | **{len(rows)}** |")
a(f"| Verified (page live + guest-post signals found) | **{len(verified_rows)}** |")
a(f"| Verified with a contact email on page | **{len(with_email)}** |")
a(f"| Failed to fetch / errored | {len(errors)} |")
a(f"| Still pending verification | {len(pending)} |")
a("")
a("### Verified prospects by niche")
a("")
a("| Niche | Count |")
a("|---|---|")
for n in sorted(ncounts, key=lambda x: -ncounts[x]):
    a(f"| {n} | {ncounts[n]} |")
a("")

a("## How this list was built")
a("")
a("No search engine was usable from this network (DuckDuckGo IP-blocks after "
  "~60 queries; Bing/Brave/Startpage/Mojeek/Ecosia all blocked or JS-only), "
  "so most of the list was grown **without any search engine**:")
a("")
a("1. **DuckDuckGo phase (181 queries)** - fitness / exercise / weight-loss / "
  "smart-home / pet / gadget niches crossed with write-for-us, guest-post and "
  "contributor intents.")
a("2. **Listicle harvesting (221 directory pages)** - guest-post directory "
  "sites (seosandwitch, writeforustechnology, blogheist, miska, marketinglad, "
  "writeforushealth, bloggerspassion) were crawled via their WordPress "
  "sitemaps, then every niche listicle page was mined for the real sites it "
  "links to. This produced the bulk of the list.")
a("")
a("Verify status is stored in `prospects_state.json`, so running "
  "`python prospect_finder.py verify` picks up the pending pool and "
  "`python make_results.py` regenerates this report.")
a("")

if shared:
    a("## Warning - shared emails (likely one owner, not independent sites)")
    a("")
    a("These contact emails appear on more than one domain. Usually that means "
      "a single owner running a network of sites (or selling paid posts), not "
      "independent blogs. Still usable, but expect a transactional pitch "
      "rather than a relationship.")
    a("")
    a("| Email | Domains |")
    a("|---|---|")
    for e in sorted(shared, key=lambda x: -len(shared[x])):
        ds = ", ".join(f"`{d}`" for d in sorted(shared[e])[:6])
        more = f" (+{len(shared[e]) - 6} more)" if len(shared[e]) > 6 else ""
        a(f"| `{esc(e)}` | {ds}{more} |")
    a("")

a("## Tier 1 - Best targets (verified, real email, strong on-page signals)")
a("")
a("Live page, explicit guest-post / contributor language, **and** a contact "
  "email on the page. Start outreach here.")
a("")
a("| # | Site | Niche | Email | Score |")
a("|---|---|---|---|---|")
for i, r in enumerate(tier1, 1):
    warn = " ⚠" if clean_email(r["emails"]) in shared else ""
    a(f"| {i} | **[{esc(r['domain'])}]({esc(r['url'])})** "
      f"| {niche_of(r['url'], r['title'])} "
      f"| `{esc(clean_email(r['emails']))}`{warn} | {r['score']} |")
a(f"|  | *({len(tier1)} total)* |  |  |  |")
a("")

a("## Tier 2 - Good targets (verified, real email, lighter signals)")
a("")
a("Live page with guest-post signals and an email. Worth a shorter pitch.")
a("")
a("| # | Site | Niche | Email | Score |")
a("|---|---|---|---|---|")
for i, r in enumerate(tier2, 1):
    warn = " ⚠" if clean_email(r["emails"]) in shared else ""
    a(f"| {i} | **[{esc(r['domain'])}]({esc(r['url'])})** "
      f"| {niche_of(r['url'], r['title'])} "
      f"| `{esc(clean_email(r['emails']))}`{warn} | {r['score']} |")
a(f"|  | *({len(tier2)} total)* |  |  |  |")
a("")

a("## Tier 3 - Verified but no email found on the page")
a("")
a("Reach these via their contact form, `/contact` page, or a "
  "`hello@` / `info@` guess.")
a("")
a("| # | Site | Niche | Score |")
a("|---|---|---|---|")
for i, r in enumerate(tier3, 1):
    a(f"| {i} | **[{esc(r['domain'])}]({esc(r['url'])})** "
      f"| {niche_of(r['url'], r['title'])} | {r['score']} |")
a(f"|  | *({len(tier3)} total)* |  |  |")
a("")

a("## How to read the score")
a("")
a("`score = (keyword hits x 10) + min(word_count / 200, 10) + 5 if email`")
a("")
a("It measures on-page evidence of accepting guest posts, **not** site "
  "quality. High scores on big authority sites (venturebeat, sitepoint, "
  "alternativeto, techtarget) mean they have a public contributor page - real "
  "but hard to land. The mid-tier niche blogs with a dedicated "
  "`/write-for-us` page are where you will actually get published.")
a("")
a("The ⚠ next to an email means that address is shared across multiple "
  "domains on this list (see the warning section above).")
a("")

a("## Suggested outreach order")
a("")
a(f"1. **Tier 1** - 10 personalised pitches this week (avoid the ⚠ ones "
  "unless you are fine with paid placements)")
a("2. **Tier 2** - 10 short pitches")
a("3. **Tier 3** via contact form - 5 more")
a(f"4. Run `python prospect_finder.py verify` to clear the {len(pending)} "
  "pending domains, then `python make_results.py` to rebuild this report")
a("")

a("## Notes")
a("")
a("- Emails are scraped from page HTML. A few still contain artefacts "
  "(e.g. `u003e...`, `subject`); the report strips the common ones but check "
  "before sending.")
a("- `lilachbullock.com` shows `your@email.com` - a placeholder, not a real "
  "address. Use its contact form instead.")
a("- `searchenginewatch.com` shows `you@company.com` - also a placeholder.")
a("- Some high-DA entries are directories or publisher networks rather than "
  "blogs: they accept paid submissions, not classic guest posts. Read the "
  "page before pitching.")
a("- Domains whose fetch failed are recorded as errors and excluded from the "
  "tiers; re-running verify retries them.")
a("")

open(HERE + "/results.md", "w", encoding="utf-8").write("\n".join(out))
print("results.md written:", len(out), "lines")
print("tier1:", len(tier1), "| tier2:", len(tier2), "| tier3:", len(tier3))
print("pending:", len(pending), "| errors:", len(errors))
print("shared emails:", len(shared))
