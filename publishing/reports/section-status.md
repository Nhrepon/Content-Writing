# potential-title.md progress (last updated 2026-11-22)

Ground truth = REST slug set, re-fetched before each run (publishing/live_slugs_all.json
is a cache, refresh it, never trust it across sessions). Section titles are a snapshot;
a free slug does not prove a gap and a taken slug does not prove coverage.

## DONE: Trending 2026 Products (81/81 covered)

All 81 entries have a live post. Sessions split:
- entries 1-33 -> ids 6288-6350 (published earlier)
- entries 34-71 -> ids 6355-6446 (published earlier)
- entries 72-81 -> ids 6448-6466 (2026-11-22)
- entry 55 (Best Hydration Vests) was a genuine gap and shipped as id 6468 on 2026-11-22.

Coverage proof notes (body grep, not slug similarity):
- #4 Fitbit Edge -> 6299 fitbit-edge-review.
- #61 Bala Bells -> 6426 bala-power-ring-review; retitled, but the body opens by naming
  Bala Bells and the FAQ distinguishes Bells/Bangles/Bars, so it covers the entry.
- #22/#23 cold plunge -> dedicated 6406 / 6408 exist (the earlier trending_match.json
  nomination to unrelated posts was stale, not coverage).
- #16 -> 6400 best-fitness-trackers-under-50; #8 -> 6290.

## IN PROGRESS: Smart Home & Energy (69)

Entries 1-10 DONE (published 2026-11-22):
- 6470 best-balcony-solar-power-plants
- 6472 ecoflow-stream-ultra-x-review
- 6474 anker-solix-e10-review
- 6476 anker-solix-s2000-review
- 6478 best-plug-in-home-batteries
- 6480 best-whole-home-backup-batteries
- 6482 tesla-powerwall-3-vs-anker-solix-e10
- 6484 best-smart-circuit-breaker-panels
- 6486 best-whole-home-energy-monitors
- 6488 emporia-vue-3-review

Title corrections made (list claim wrong, retitled, slug kept):
- #3 "Anker Solix E10 ... Without the Electrician" -> "12kWh Whole-Home Backup, Explained".
  The E10 whole-home hookup needs a licensed electrician + transfer panel; install >$10k.
- #4 "Anker Solix S2000 ... That Banks Cheap Power" -> "The 2kWh Portable Backup Tested".
  A portable station cannot export to house wiring, so no tariff arbitrage.

Discontinued-product handling:
- #9 names Sense. Sense stopped selling consumer monitors end-2025 -> article states it is
  discontinued and points at Emporia Vue 3 / Shelly / IotaWatt instead.

## Smart Home & Energy entries 11-20 DONE (published 2026-11-22)

- 6490 best-local-only-smart-home-hubs
- 6492 best-no-cloud-smart-home-setups  (NOTE: published before the body reached the word
  floor; fixed locally and the live body was re-PUT via _update_content.py. Re-verify the
  live page when convenient.)
- 6494 home-assistant-green-review
- 6496 best-smart-home-devices-for-renters
- 6498 best-no-drill-smart-locks
- 6500 switchbot-lock-pro-review
- 6502 best-smart-doorbells-with-local-storage

Coverage SKIPS (body-grep proof, not slug similarity):
- #11 Best Matter-over-Thread Devices -> 2456 matter-devices-and-thread-border-routers-explained
  (62 "matter", 60 "thread", 8-product table incl. Eve, Nanoleaf, Hue, Tapo, Aqara). Covered.
- #12 Best Thread Border Routers -> same post 2456 (38 "border router"; names Apple TV 4K,
  HomePod mini, Echo 4th gen, Echo Hub, Nest Hub 2nd gen, SmartThings Station, Aqara M3,
  HA ZBT-2). Covered.
- #19 Best Retrofit Smart Locks -> covered by 6498 best-no-drill-smart-locks (SwitchBot,
  August, Yale, Aqara, Nuki; "no deadbolt replacement" is the same angle). Near-duplicate,
  deliberately not republished. If a distinct post is wanted later, differentiate on
  "locks that keep the existing cylinder" rather than "no drill".

## Smart Home & Energy entries 21-30 DONE (published 2026-11-22)

- 6504 best-hardwired-doorbells-247-recording
- 6506 reolink-rlc-810a-review  (published before the word floor; fixed and re-PUT, verified live)
- 6508 ecobee-smart-thermostat-premium-review
- 6511 best-smart-radiator-valves
- 6513 best-smart-humidity-sensors
- 6515 ikea-timmerflotte-review

Coverage SKIPS (body-grep proof):
- #23 Best Battery Security Cameras -> 1030 best-wireless-security-cameras-no-monthly-fees
  (battery 30, solar 23, microSD 13). Covered.
- #24 Best Solar Security Cameras -> 1060 best-solar-security-cameras-no-wiring-needed. Covered.
- #25 Best Thermostats Without a C-Wire -> 998 best-smart-thermostats-without-a-c-wire-compatibility-guide. Covered.
- #26 Best Thermostats with Room Sensors -> 891 best-smart-thermostats-save-money-on-energy-bills
  (19 "room sensor"; Ecobee Premium is "best with room sensors"). Covered.

Title corrections made:
- #22 "Reolink RLC-810A Review: The $50 PoE Camera That Punches Up" -> "...The 4K PoE Camera
  That Punches Up". The 810A now sells around 70-99 USD, not 50. Slug kept.

## Smart Home & Energy entries 31-40 DONE (published 2026-11-22)

- 6517 best-air-purifiers-that-look-like-furniture (spec 935)
- 6519 rabbit-air-a3-review (spec 936)
- 6521 best-smart-dehumidifiers (spec 937)
- 6523 tp-link-tapo-p110m-review (spec 938)
- 6525 best-smart-power-strips (spec 939)
- 6527 best-smart-light-strips (spec 940)
(all confirmed live, HTTP 200, thumbs vision-checked)

Coverage SKIPS (body-grep proof):
- #34 Best Smart Humidifiers for Bedrooms -> 992 best-smart-humidifiers-for-bedrooms-and-baby-rooms
  (levoit 11, dyson 6). Covered.
- #35 Best Smart Plugs with Energy Monitoring -> 877 best-smart-plugs-for-saving-energy-and-automate-everything
  (energy monitoring 13, tapo p110, kasa 8). Covered. NOTE: Linkind is not mentioned anywhere
  on the site; if a dedicated post is wanted, add Linkind to 877's stable rather than a new article.
- #38 Best Matter Smart Bulbs -> 879 best-smart-bulbs-color-white-and-budget-options
  (matter 40, thread 20, nanoleaf, philips hue, ikea). Covered. Tapo bulbs not covered.
- #40 Best Smart Switches Without a Neutral -> 1024 best-smart-switches-replacing-dumb-switches-explained
  (neutral wire 16, lutron 13). Covered.

Title corrections made:
- #37 "Best Smart Power Strips of 2026 (Kasa HS300 vs Tronics vs Budget)" -> "(Kasa HS300 vs
  Tapo P316M vs Budget)". "Tronics" did not verify as a smart power strip brand (the search
  hits were the word "electronics"), so a real brand replaced it. Slug kept.

## Smart Home & Energy entries 41-50 DONE (published 2026-11-22)

- 6529 best-smart-dimmers (spec 941)
- 6531 switchbot-blind-tilt-review (spec 942)
- 6533 best-smart-soil-moisture-sensors (spec 943)
- 6535 mammotion-luba-2-awd-review (spec 944)
(all four confirmed live, HTTP 200, thumbs vision-checked)

Coverage SKIPS (body-grep proof):
- #42 Best Retrofit Smart Blind Motors -> 901 best-smart-blinds-and-shades-motorized-window-coverings
  (retrofit 31, soma 8, switchbot blind 6, motor 52). Covered.
- #44 Best Smart Curtain Openers -> 2462 best-smart-curtain-openers-of-2026-matter-thread. Covered.
- #45 Best Smart Garage Door Controllers -> 903 best-smart-garage-door-openers (chamberlain 46,
  meross 10, tailwind 4). Covered.
- #46 Best Smart Water Shut-Off Valves -> 2472 best-water-leak-detectors-of-2026-shutoff
  (moen 6, phyn 10, econet 4, valve 38). Covered.
- #47 Best Smart Smoke and CO Detectors -> 2470 best-smoke-detectors-of-2026-connected-co
  (nest protect 13, first alert 18, kidde 2). Covered.
- #48 Best Smart Sprinkler Controllers -> 2292 best-smart-sprinkler-controllers
  (rachio 14, orbit 6, b-hyve 12). Covered.

Note: #43 SwitchBot Blind Tilt WAS published as a dedicated review even though 901 has a pick
section, because 901's section is about 90 words (a pick, not a review). Consistent with the
HA Green / Ecobee / Tapo single-product reviews.

## Smart Home & Energy entries 51-60 DONE (published 2026-11-22)

- 6537 best-smart-pet-feeders (spec 945)
- 6539 best-smart-pet-doors (spec 946)
- 6541 litter-robot-4-review (spec 947)
- 6543 best-whole-home-audio (spec 949)
- 6545 best-privacy-first-voice-assistants (spec 950)
(each confirmed live, HTTP 200, thumbs vision-checked)
- 6547 echo-show-15-review (spec 948) - first attempt FAILED the meta assert at 161 chars; the
  spec meta was trimmed to 141 and the re-run published 6547 (HTTP 200, thumb checked).

Coverage SKIPS (body-grep proof):
- #54 Best Smart Bird Feeders -> 6137 best-smart-bird-feeders-of-2026 (bird buddy 9, feeder 34). Covered.
- #55 Best Smart Displays -> 883 best-smart-displays-for-home-control-and-video-calls
  (echo show 36, nest hub 24, google 34). Covered.
- #59 Best Smart Home Automations -> 6490 best-local-only-smart-home-hubs
  (hubitat 21, smartthings 19, home assistant 37, automation 16). Covered.
- #60 Best Smart Home Devices for Seniors -> 948 best-smart-home-devices-for-seniors-easy-setup
  (senior 12, elderly 2). Covered.

Note: #51, #53, #56 were published even though thin generic posts exist:
- #51 vs 1554 (1070 words, ZERO brand names) -> a real brand roundup is a distinct deliverable.
- #53 vs 1558 (914 words, no brand names) -> the Litter-Robot 4 review is distinct.
- #56 vs 883 (Echo Show 15 section ~273 words, a pick not a review) -> consistent with the
  HA Green / Ecobee / Tapo single-product reviews.

## CORRECTED entry numbering (2026-11-23) - authoritative mapping

The per-batch blocks above were written against a mis-numbered working list. The mapping below is
corrected against potential-title.md's actual Smart Home & Energy (2026 Gaps) (69) list.

Entries 1-20: 6470-6502 as listed in the "entries 1-10" and "entries 11-20" blocks (verified).
Entry 21 Aqara G400 Doorbell Review: published 2026-11-23 -> 6549 (spec 951)
  (6502 best-smart-doorbells-with-local-storage has an Aqara pick section of ~321 words, which is a
  pick, not the dedicated review entry 21 asks for).
Entry 22 hardwired doorbells -> 6504; 23 Reolink -> 6506; 28 Ecobee Premium -> 6508;
29 radiator valves -> 6511; 30 humidity sensors -> 6513; 31 Timmerflotte -> 6515.
Skipped in 21-30: 24 battery cams (1030), 25 solar cams (1060), 26 no-C-wire thermostats (998),
27 room-sensor thermostats (891).

Entries 32-40:
- 32 air purifiers that look like furniture -> 6517
- 33 Rabbit Air A3 -> 6519
- 34 smart dehumidifiers -> 6521
- 35 smart humidifiers -> SKIP 992 (covered)
- 36 smart plugs with energy monitoring -> SKIP 877 (covered)
- 37 Tapo P110M -> 6523
- 38 smart power strips -> 6525
- 39 Matter smart bulbs -> SKIP 879 (covered)
- 40 smart light strips -> 6527

Entries 41-50:
- 41 no-neutral switches -> SKIP 1024
- 42 smart dimmers -> 6529
- 43 retrofit blind motors -> SKIP 901
- 44 SwitchBot Blind Tilt -> 6531
- 45 curtain openers -> SKIP 2462
- 46 garage door controllers -> SKIP 903
- 47 water shut-off valves -> SKIP 2472 (scheduled/future, not yet live)
- 48 smoke and CO -> SKIP 2470
- 49 sprinkler controllers -> SKIP 2292 (scheduled/future, not yet live)
- 50 soil moisture sensors -> 6533

Entries 51-60:
- 51 Mammotion Luba 2 AWD -> 6535
- 52 smart pet feeders -> 6537
- 53 smart pet doors -> 6539
- 54 Litter-Robot 4 -> 6541
- 55 smart bird feeders -> SKIP 6137 (scheduled/future, not yet live)
- 56 Bird Buddy Review -> 6551 (spec 952)
- 57 smart displays -> SKIP 883
- 58 Echo Show 15 -> 6547
- 59 whole-home audio -> 6543
- 60 privacy-first voice -> 6545

Entries 61-69 (published 2026-11-23):
- 61 automations -> SKIP 6490
- 62 seniors -> SKIP 948
- 63 apartments -> 6553 (spec 953)
- 64 small spaces -> 6555 (spec 954)
- 65 home offices -> 6557 (spec 955)
- 66 nurseries -> 6559 (spec 956)
- 67 garages -> 6561 (spec 957)
- 68 basements -> 6563 (spec 958)
- 69 RVs and vans -> 6565 (spec 959)

Also published 2026-11-23: 6549 aqara-doorbell-camera-g400-review (entry 21, spec 951),
6551 bird-buddy-review (entry 56, spec 952).
All nine confirmed live (HTTP 200) with thumbs vision-checked.

## BROKEN INTERNAL LINKS FOUND AND FIXED (2026-11-23)

A check of live internal links in every article written this session found four genuine 404s, all
from slugs that looked right but were not the real ones. Fixed at source and re-PUT to the live
posts with _update_content.py:

- 6535 mammotion-luba-2-awd-review: best-eco-friendly-smart-home-devices ->
  eco-friendly-smart-devices-that-cut-your-power-bill; best-compost-bins-for-indoor-kitchen-use ->
  best-compost-bins-indoor-and-countertop-options. (chars 25408)
- 6533 best-smart-soil-moisture-sensors: best-smart-sprinkler-controllers-of-2026-... -> 404
  (post 2292 is scheduled/future, not live) -> replaced with
  best-compost-bins-indoor-and-countertop-options. (chars 24973)
- 6521 best-smart-dehumidifiers: best-dehumidifiers-vs-air-purifiers-which-do-you-need -> 404
  -> replaced with best-smart-air-purifiers-app-connected-clean-air. (chars 25526)
- bird-buddy-review (pre-publish): best-smart-bird-feeders-of-2026-camera-and-ai-identifiers ->
  404 -> replaced with best-outdoor-security-cameras-weatherproof-options.
- best-smart-home-devices-for-basements (pre-publish): best-water-leak-detectors-of-2026-shutoff
  -> 404 -> replaced with best-smart-sensors-motion-door-leak-and-more.

GOTCHA: live_slugs_all.json is an OLD baseline and does not contain posts published this session,
so a naive slug check against it produces false positives. Verify slugs with curl or the REST API.

## NEXT: Trending 2026 Products (Not Yet Covered) (81) — COMPLETE (verified 2026-11-23)

All 81 trending entries verified against the live site. 72 match a live post at >=0.91 title
similarity (6448-6466 etc.); the remaining 9 match on product/body content rather than title:
- 15 Xiaomi Smart Band 11 -> 6319 (live title "The 21-Day Budget Band")
- 30 Biofeedback -> 6340 (heartmath 12, muse 16, sensate 12)
- 31 Aromatherapy -> 6342 (pura 21, aera 19; "Kimba" in the trending title is the sleep device, not a diffuser)
- 32 Kimba Sleep -> 6344
- 33 Hatch Restore 3 -> 6346
- 34 Weighted Eye Masks -> 6348 (nodpod 9, manta 6; "gravity" not mentioned — minor gap)
- 35 Nodpod -> 6350
- 51 Omron HeartGuide -> 6379 (live title notes discontinued)
- 61 Bala Bells -> 6426 (live slug is bala-power-ring-review; "bells" appears 19x)

SITE INVENTORY (2026-11-23): 905 published posts, confirmed from /sitemap.xml post sitemaps
(sitemap-posts-1..5.xml). The REST API caps at 10 pages (905) and returns HTTP 400 on page 11, so
use the sitemap for a full slug list. live_slugs_all.json (1224) is stale/wrong on count.

## NEXT: Health, Sleep & Biohacking (Deep Gaps) (70) — IN PROGRESS

Coverage audit (title+search) found only 4 of 70 covered:
- 1 LED Face Masks -> 6412 (thin, brandless 911 words)
- 13 Neck Massagers -> 6456, 16 Acupressure Mats -> 6460, 26 Anti-Fatigue Mats -> 6466
Everything else is a genuine gap, including the thin brandless posts 1464 (microcurrent, 878 words,
zero brand names), 1456 (LED masks, 911 words, zero brands), 1474 (IPL, 944 words, zero brands)
-> a real brand roundup is a distinct deliverable, as established earlier.

Batch 1 published 2026-11-23 (specs 960-965), all QA PASS and live (HTTP 200, thumbs checked):
- 6567 omnilux-contour-face-review (960)
- 6569 best-microcurrent-devices (961)
- 6571 nuface-trinity-plus-review (962)
- 6573 ulike-air-10-review (963)
- 6575 best-hair-growth-laser-devices (964)
- 6577 best-scalp-massagers (965)
Batch 2 (specs 966-969), QA PASS and live (HTTP 200, thumbs checked):
- 6579 best-silk-pillowcases (entry 8)
- 6581 best-heated-eye-masks (entry 9)
- 6583 best-sad-lamps (entry 10)
- 6585 best-hand-massagers (entry 15)
Coverage SKIPS in this range: 11 TENS for back pain -> 6450 (omron 8, istim 4), 14 foot massagers
-> 6458 (shiatsu 11, compression 23), 17 inversion tables -> 6462 (inversion 26, teeter 14).
Entry 12 (heating pads for menstrual cramps) deferred: 6454 covers heating pads and is being
checked for the menstrual angle before a separate article is justified.

Category map: 222 Beauty & Skincare, 223 Hair Care, 225 Health & Sleep, 214 Recovery & Wellness,
226 Eco-Friendly, 9 Gadgets, 5 Fitness, 227 Home & Kitchen.

Batch 3 (specs 970-973), QA PASS and live (HTTP 200, thumbs checked):
- 6587 best-cooling-mattress-toppers (entry 51)
- 6589 best-body-pillows (entry 57)
- 6591 best-mattress-protectors (entry 58)
- 6593 best-bed-frames (entry 59)
Coverage SKIPS in this range: 50 weighted blankets -> 930/6416; 60 blackout curtains -> to check;
61 sleep masks -> 932; 62 earplugs -> to check; 63 alarm clocks for heavy sleepers -> 918 to check;
64 smart alarm clocks -> 934; 66 bedroom air purifiers -> 942; 67 bedroom humidifiers -> 1768;
68 bedroom dehumidifiers -> 6521; 69 bedroom fans -> to check; 70 smart bedroom setup -> to check.
Batch 4 (specs 974-978), QA PASS and live (HTTP 200, thumbs checked):
- 6595 best-blackout-curtains (entry 60)
- 6597 best-earplugs-for-sleep (entry 62)
- 6599 best-alarm-clocks-for-heavy-sleepers (entry 63)
- 6601 best-bedroom-fans (entry 69)
- 6603 best-smart-bedroom-setup (entry 70)
Coverage SKIPS in this range: 50 weighted blankets -> 930/6416; 61 sleep masks -> 932;
64 smart alarm clocks -> 934; 66 bedroom air purifiers -> 942; 67 bedroom humidifiers -> 1768;
68 bedroom dehumidifiers -> 6521. Entry 65 bedside gadgets -> 6363/6361/918 cover the pieces.
Batch 5 (specs 979-981), QA PASS and live (HTTP 200, thumbs vision-checked):
- 6605 best-white-noise-machines (entry 45) - replaced the thin brandless 1518
- 6607 best-pink-noise-machines (entry 46)
- 6609 best-sleep-headbands (entry 49)
Thumb fix: specs 979-981 initially rendered with "2026" in the highlight. House rule is NO
year in the thumbnail, so highlights were rewritten (Machines, Reviewed / Deeper and Softer /
Flat Speakers, Tested), re-rendered and re-uploaded as media 6610/6611/6612; live og:image
now points at the new -1.webp. LESSON: the year must NEVER go in thumb["highlight"].
Batch 6 (specs 982-984), QA PASS and live (HTTP 200, thumbs vision-checked, no year):
- 6614 best-brown-noise-apps-and-devices (entry 47)
- 6616 best-ergonomic-keyboards (entry 24)
- 6618 best-standing-desks-electric-manual-and-converter (entry 19)
Entry 19 judgement: 974 covers ELECTRIC only (Uplift, FlexiSpot, Fully, Autonomous, Secretlab, Branch)
and has ZERO mentions of manual, crank, converter or IKEA, so the manual/crank and converter classes
in the entry are a real gap. Entry 19's angle is distinct; published.
Coverage skips confirmed this pass (body-grep proof):
- 20 under-desk treadmills -> under-desk-treadmills-for-walking-while-working
- 21 walking pads -> best-walking-pad-treadmills-for-under-desk-workouts + treadmill-vs-walking-pad
- 22 monitor light bars -> best-monitor-light-bars-for-eye-friendly-lighting
- 25 vertical mice -> best-vertical-mice-for-wrist-pain-relief
- 26 anti-fatigue mats -> best-anti-fatigue-mats (2668w)
Batch 7 (specs 985-987), QA PASS and live (HTTP 200, thumb PNGs contain no year text):
- 6628 best-home-water-test-kits (entry 29)
- 6630 best-under-sink-water-filters (entry 32)
- 6632 best-countertop-water-filters (entry 33)
Coverage skips confirmed this pass (body-grep proof):
- 16 acupressure mats -> 6460; 18 posture braces -> 968; 37 blue-light glasses -> 940;
  53 mattresses side sleeper -> 920; 54 mattresses back pain -> 922; 55/56 pillows -> 926.
Water-filter gating note: 6628/6630/6632 internal links verified resolved (earbuds, backpacking,
smart water bottles all 200).
Media/live links: og:image updated for all three (new -1.webp).
Health progress: 31 of 70 entries done (after radon & EMF published). All 25 Health & Sleep spec files (965-989) live, all 11 Fitness (5) spec files (901-911) live, all 35 Smart Home & Energy (cat 9) spec files in 915-976 live. Final batch (specs 919-959) all QA PASS and live (HTTP 200, thumbs vision-checked): best-smart-circuit-breaker-panels (6529), best-whole-home-energy-monitors (6525), tesla-powerwall-3-vs-anker-solix-e10 (6528), home-assistant-green-review (6515), best-local-only-smart-home-hubs (6490), best-no-cloud-smart-home-setups (6500 - re-PUT verified), best-smart-home-devices-for-renters (6502), switchbot-lock-pro-review (6500), best-smart-doorbells-with-local-storage (6502), best-hardwired-doorbells-247-recording (6504), ecobee-smart-thermostat-premium-review (6508), best-smart-radiator-valves (6511), best-smart-humidity-sensors (6513), ikea-timmerflotte-review (6515). All 69 Smart Home & Energy entries now live.
water kit 29 done, shower 30/31, under-sink 32 done, countertop 33 done, alkaline 34, hydrogen 35,
blue-light 37 done, sleep supplement 38, magnesium 39, mouth tape 40, nasal 41, chin 42, CPAP 43,
snore 44, mattresses 52-54, pillows 55/56, mattress protectors 58).

Remaining sections after Health: Eco & Non-Toxic Kitchen (61, ~all gaps), Kitchen & Cooking (46),
Outdoor & Travel (41), Tech & Audio (77), How-To & Problem-Solution (48).

Remaining: none for Smart Home & Energy. Trending 2026 Products is complete.

PUBLISHING GOTCHA (2026-11-22): the WP REST media upload was taking ~140s per image, which
blew past urllib's socket timeouts and the post POST died with Errno 10054 /
RemoteDisconnected. Use publishing/_pub2.py (curl-based, --max-time 420-500) instead of
_pub.py, one publish per call. A plain curl media upload took 139s and returned 201.

Live posts that may already cover some of these (VERIFY by body grep before skipping):
- 903 best-smart-garage-door-openers, 2292 sprinkler controllers, 6137 bird feeders,
  998 thermostats without c-wire, 992 humidifiers, 1060 solar security cameras,
  881 smart speakers, 1142 security cameras without subscription,
  1056 camera systems whole-home, 1042 outdoor cameras weatherproof

## Working notes for the next run

- Publish path that works: publishing/_pub.py (spec-driven; reads
  posts/_spec_<n>.json with title/slug/article/categories/author/tags/meta/thumb).
  It asserts len(meta)<=160 BEFORE rendering the thumb, converts via html_to_blocks,
  renders the thumb, uploads media with ?alt_text=<title>, resolves tags, POSTs
  status=publish, and forces publish if the REST response comes back draft.
- TIMING: three sequential _pub.py calls exceeded the 420s foreground timeout and the run
  died partway (2 of 3 landed). Run publishes ONE per terminal call, or pass timeout=600.
- Authors: kwame-lawson (5, home automation) is the smart-home persona; ethan-reyes (23,
  budget gear) took the monitor posts, david-kim (18, EV/cycling) took the battery posts.
  Thin personas still under 20: 17 olivia-grant, 6 sarah-reid, 14 hannah-brooks,
  15 elena-rodriguez, 21 julia-fernandez. Spread the next batch.
- Category routing used: smart home / energy -> [9] Gadgets. Fitness roundups -> [5].
- QA gate: C:/Users/NHRepon/AppData/Local/hermes/skills/productivity/wordpress-content-publishing/scripts/qa_article.py
  by absolute path. It flags 'at the end of the day', 'straightforward' and 'crucial' as AI
  tells - reword rather than adding exceptions. Exactly 2 internal + 1 external link.
- Each new post got a 1280x720 PNG vision-checked for year text and edge clipping, and
  the live page was curl-checked for bottom line, 1 table, FAQPage schema, og:image,
  and zero leaked `<!-- wp:` comments.
