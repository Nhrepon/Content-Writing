# Backlink Outreach — Build Report, 27 Sep 2026

Everything below was executed and verified against the live network. No email was sent.

---

## 1. MEDIUM ARTICLES — 3 written, ready to publish

Location: `C:\Users\NHRepon\Desktop\content\medium_articles\`

| File | Working title | Anchor post |
|---|---|---|
| `01_against_buying_a_treadmill.md` | The Honest Case Against Buying a Treadmill | /treadmill-vs-walking-pad/ |
| `02_air_quality_monitor_60_dollars.md` | What a $60 Air Quality Monitor Can and Cannot Tell You | /best-air-quality-monitors/ |
| `03_matter_smart_home_2026.md` | Matter Killed the Smart Home Argument | /best-smart-home-hubs-matter-and-thread-explained/ |

Anchored to specific top posts rather than the whole catalogue, as asked. Each is
1,000–1,200 words, written to be useful first: every one argues *against* buying
something, which is the angle that gets shared on Medium. One plain URL mention each,
no affiliate links, no canonical tag (Medium rejects cross-domain canonicals).

**Expected value: referral traffic and brand mentions only. No link equity** —
Medium sets `rel="nofollow"` on all outbound links. Post manually; do not automate.

---

## 2. QUORA ANSWERS — 6 written

Location: `C:\Users\NHRepon\Desktop\content\quora_answers.md`
Posting guide: `C:\Users\NHRepon\Desktop\content\quora_posting_checklist.md`

Anchored to: treadmill vs walking pad, air quality monitors, Matter vs Thread,
water flosser vs floss, smart home value, home squat racks.

Written to work with the link **stripped**, since Quora removes outbound links from
most accounts. Brand mentioned exactly once per answer, as the subject of a sentence,
never as an inserted URL. Checklist covers the 2–3 answers/week cadence and the
account-restriction rules.

**Expected value: near zero backlinks, some brand-search visibility. Post 2–3/week
for a month, then judge honestly and stop if there's no signal.**

---

## 3. BROKEN-LINK OUTREACH — built, run, and the honest result

New scripts, all read-only against the network, none send mail:

| Script | Purpose |
|---|---|
| `rebuild_pool.py` | Rebuild the cold-pitch pool from all 320 verified prospects |
| `enrich_emails.py` | Find emails for the 144 verified prospects that had none |
| `merge_enriched.py` | Merge enrichment into the pool, re-apply the safety filter |
| `build_broken_link_pool.py` | Build a broad, tiered pool (185 targets) for link outreach |
| `broken_link_outreach_v2.py` | Fixed broken-link scanner (5 bug fixes, see below) |
| `filter_broken_links.py` | Strict final gate before any draft is allowed |
| `wfu_dead_page.py` | Find prospects whose own write-for-us page is dead |

### Bugs found and fixed in the existing pipeline

The old `broken_link_outreach.py` had five real defects:

1. **It matched replacement posts against the page URL**, which contains no topical
   words, so the suggested substitute was effectively random. Now it captures the
   **anchor text** — the only reliable signal for what a dead link pointed at.
2. **Share/phone links counted as broken.** The v1 run reported
   `https://api.whatsapp.com/send` and `http://+91 8561092679/` as broken links.
   Both are now excluded.
3. **403 was treated as dead.** `sehat.com` is live; it just blocks bots. 403/429/0
   are now "unknown", not "broken".
4. **`pages.index((u, ""))` matched by value** and could rewrite the wrong page.
5. **It read `outreach_pool.json` regardless of the POOL constant**, so after I
   pointed the script at the new pool it silently scanned only 28 of 185 sites.

### Data problems found

- `slh_posts.json` held only **10 of 602 posts** (it was one page of a paginated
  endpoint). Refetched the full set — the broken-link matcher was matching against
  10 posts before.
- The outreach pool had shrunk to **25 entries**. Root cause: 148 of 320 verified
  prospects were dropped for having no email. Enrichment recovered **45 new contacts**
  (28 on their own domain).
- A niche gate that hard-filters off-topic sites is right for cold guest-post pitches
  but wrong for broken-link outreach, where relevance is proven per-link. Hence two
  pools: a strict one (28) for pitches, a tiered broad one (185) for link outreach.

### Result: 69 candidates found, 0 qualified to send

| Rejection reason | Count |
|---|---|
| status 0 (timeout/blocked — not proven dead) | 53 |
| tier 3 (general blog, not fitness/tech) | 5 |
| anchor had <2 concrete topic words | 4 |
| status 502 | 4 |
| anchor was recruitment spam | 2 |
| status 500 | 1 |

Every one of the 11 genuine 404/410s was a job posting, a product page, or a Quora
link. **Not one was a usable content citation.**

Three drafts the looser pass produced were wrong and have been moved out of the
outbox to `broken_link_rejected\`: two matched a "Best Baby Monitors" post to a
recruitment ad that merely shared the word "video", and one claimed a Berkeley page
was dead when it had merely timed out.

**Verdict: do not send broken-link email this round.** The 185-site pool is real, but
these sites cite other sites rarely, and the ones they cite are mostly job boards and
retailers. This channel needs a deeper crawl of resource-page directories to pay off,
not more of the same prospect list.

### Write-for-us audit: 185 checked, 3 dead, all off-niche

`topuniversities.com`, `converge.org.nz`, `thestudentpocketguide.com` — all
education/student sites with no reader overlap. Drafts are in `broken_link_rejected\`
and should not be sent.

---

## Files changed

New: `rebuild_pool.py`, `enrich_emails.py`, `merge_enriched.py`,
`build_broken_link_pool.py`, `broken_link_outreach_v2.py`, `filter_broken_links.py`,
`wfu_dead_page.py`, `medium_articles/01..03`, `quora_answers.md`,
`quora_posting_checklist.md`, `this report`

Regenerated: `slh_posts.json` (10 → 602), `outreach_pool.json` (24),
`broken_link_pool.json` (185, new), `broken_link_findings.json`,
`broken_link_qualified.json` (0), `broken_link_rejected.json`

Backups: `outreach_pool.json.bak-25`, `broken_link_state.v1.bak`,
old drafts moved to `broken_link_rejected\`

## Recommended next step

Send nothing from this round. The highest-value move is adding resource-page
directories ("best fitness gadgets", "top 50 smart home devices") as explicit
broken-link seed sites — those are the pages that carry dead citations. That is a
small addition to `build_broken_link_pool.py` once a directory list exists.
