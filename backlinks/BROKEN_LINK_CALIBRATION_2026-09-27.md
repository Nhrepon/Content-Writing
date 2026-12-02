# Broken-Link Outreach — Final Calibration, 27 Sep 2026

Authoritative result after seeding with real resource pages and adding a mandatory
second probe. **No email is recommended for sending from this channel.**

## What was done

Built and ran a sitemap-driven resource-page harvester, because the earlier pass
seeded from homepages and write-for-us pages — which carry no external citations at all.

| Stage | Result |
|---|---|
| `resource_page_harvest.py` — sitemap crawl of 185 pool sites | 88 sites, **1,733 resource pages** |
| `broken_link_outreach_v2.py` — 1,751 requests over those pages | **177 candidates** (vs 69 before) |
| `filter_broken_links.py` — strict gate + second live probe | **0 qualified**, 2 inconclusive |

## Why 0 qualified, honestly

The gate requires: HTTP 404/410, confirmed dead on a *second independent probe*,
anchor carrying 2+ concrete topic words, no spam/recruitment language, and a
SmartLifeHubs post matching on 2+ topic words.

| Rejection reason | Count |
|---|---|
| status 0 (timeout/blocked — never proven dead) | 82 |
| anchor had <2 concrete topic words | 73 |
| status 503 / 502 / 500 (server error, not proof of removal) | 17 |
| anchor was spam/promo/recruitment | 3 |
| second probe showed the link is NOT dead | 0 |
| confirmed dead + topically matched | **0** |

The 1751 requests produced a lot of noise and almost no signal. Guest-post
directories and small blogs simply do not cite external resources often, and the
citations they do carry are job boards, retailers, and affiliate redirects.

## The 2 inconclusive cases — both resolved by hand

**1. `amzn.to/2FzypTa` — FALSE POSITIVE, do not contact anyone.**
The shortlink 404s to both urllib and curl, but it redirects to a **live Amazon
product page** for the Wahoo TICKR heart rate monitor. Amazon serves 404 to
non-browser clients as an anti-bot measure. Emailing the site "your link is dead"
when it points at a purchasable product would be a credibility-ending mistake.

Lesson: **Amazon and most affiliate networks bot-block with 404.** A 404 from a
retailer or shortener is not evidence of removal. Exclude `amazon.*`, `amzn.to`,
and similar hosts from the scanner entirely.

**2. `pcworld.com/.../travel_smart_the_best_tech_gear_for_the_road.html` — genuinely 410.**
Really dead. But the anchor is travel tech gear and the best-matching post we have
is "Best Kitchen Tech Gadgets". A 2-word overlap between "tech" and "gadgets" is not
a real topical match — it would read as spam to the recipient. Correctly not sent.

## Bugs found and fixed during this pass

- **`urlsplit(bare_domain).netloc` returns `''`** — pool stores `sandandsteelfitness.com`,
  not a URL, so every draft greeted "Hi  team," with an empty host. Added `host_of()`.
- **Single-probe decisions are unsafe.** The Wahoo link taught this the hard way.
  Every candidate now gets a second redirect-following probe before it can qualify.
- **`status 0` was being treated as "alive"** in the recheck, which silently dropped
  the only two real candidates. Status 0 is *inconclusive*, not alive; those are now
  written to `broken_link_needs_browser_check.json` for a human to resolve.

## Verdict

**Do not run broken-link outreach against the guest-post prospect pool.** The
channel is structurally wrong for it: these sites cite other sites rarely, and what
they cite is commercial. The 1,733 harvested resource pages did raise candidate
volume 2.5x, but yield per request is still ~0.

If this channel is ever worth revisiting, the seed must be different — large
independent blogs with genuine external citation (not guest-post directories), which
this pipeline does not currently have a list of. That is a new prospect source, not a
tuning problem.

## Files

- `resource_page_harvest.py` — sitemap resource-page harvester
- `resource_pages.json` — 1,733 pages across 88 sites
- `filter_broken_links.py` — strict gate with live recheck
- `broken_link_needs_browser_check.json` — 2 held for manual review
- `broken_link_qualified.json` — empty
- `broken_link_rejected.json` — 175 rejections with reasons
- `make_broken_link_drafts.py` — draft generator (unused this round)

Outbox is empty. Nothing was sent.
