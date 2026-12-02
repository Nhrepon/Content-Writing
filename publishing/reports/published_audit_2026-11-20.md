# Published-post audit (raw editor content)

Source: 764 published posts fetched with `context=edit`, checked against the current brief (intro + H2/H3 + comparison table + FAQ in `div.faq-group` + 'The bottom line'), humanizer rules (no em dashes, no filler phrases), link minimums, and thumbnail-only style.

## How to read this

`<!-- wp:... -->` block markup appears in 672 posts because the whole site was re-saved through the
editor on 2026-11-19; it is not by itself proof of a manual edit. The reliable signals are real
`<img>` tags in the stored body (Tier A) and thin word counts (Tier B). The theme injects its own
images/schema into `content.rendered`, so this audit uses `context=edit` raw content throughout.

## Headline numbers

- total published: 764
- contain `<img>` in body (breaks thumbnail-only style): 35
- stored as Gutenberg block markup (opened/edited in the editor): 672
- under 800 words (stub-length): 315
- 800-1199 words: 111
- 1200-1599 words: 159
- 1600+ words: 179
- no FAQ block: 670
- no 'The bottom line': 667
- no comparison table: 73
- fewer than 2 internal links: 667
- no external link: 733
- em dashes present: 746
- AI-tell phrases (delve/testament/in conclusion/etc.): 53

## Tier A - fix first (style violation: images embedded in the body)

35 posts embed images in the body, which the current style forbids (thumbnail only, no body media).

| id | words | slug | flags |
|---|---|---|---|
| 5827 | 4778 | breathing-exercises-to-lower-blood-pressure | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(1),EM(1748) |
| 2304 | 642 | best-compost-bins-outdoor | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(642),INT(0),NO_EXT,EM(86) |
| 2308 | 608 | best-worm-composting-bins | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(608),INT(0),EM(70) |
| 2306 | 735 | best-kitchen-countertop-composters-of-electric-lomi-rivals | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(735),INT(0),EM(90) |
| 1098 | 1289 | how-to-reduce-plastic-waste-at-home | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1289),INT(0),EM(162) |
| 1070 | 2266 | best-compost-bins-indoor-and-countertop-options | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(394) |
| 849 | 1406 | best-kids-fitness-trackers | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1406),INT(0),NO_EXT,EM(126) |
| 795 | 1268 | how-to-fix-tight-hips-10-mobility-exercises-that-work-fix | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1268),INT(0),NO_EXT,EM(125) |
| 681 | 1541 | how-to-build-muscle-at-home-without-weights | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1541),INT(0),NO_EXT,EM(178) |
| 521 | 4820 | kegel-exercise-to-strengthen-pelvic-floor-muscles | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(962) |
| 513 | 2108 | kegel-exercise-benefits-a-comprehensive-guide | BODY_IMG,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE |
| 507 | 1809 | kegel-exercises-benefit-sexually-guides-tips-and-tricks | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(452),AI:in conclusion |
| 504 | 1810 | kegel-exercises-for-women-benefits-guides-and-tips-for-success | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(328) |
| 501 | 2066 | kegel-exercises-for-pregnant-women | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(512) |
| 498 | 3171 | kegel-exercises-benefits-sexually-for-males | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(472),AI:in conclusion,when it comes to |
| 495 | 1655 | pelvic-floor-exercises-for-women | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(408) |
| 492 | 574 | kegel-exercises-for-men-to-last-longer-in-bed | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,TINY(574),INT(0),NO_EXT,EM(178) |
| 486 | 1059 | how-to-do-kegel-exercises-to-tighten-pelvic-floor-muscles | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,SHORT(1059),INT(0),NO_EXT,EM(264) |
| 483 | 1648 | pelvic-floor-exercises-for-men | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(416) |
| 480 | 1408 | how-to-do-pelvic-floor-exercises | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_BOTTOM_LINE,THIN(1408),INT(0),NO_EXT,EM(212) |
| 477 | 1967 | pelvic-floor-exercises | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(496) |
| 474 | 1228 | what-are-kegel-exercises-and-how-do-you-do-them | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,THIN(1228),INT(0),NO_EXT,EM(260) |
| 468 | 1838 | kegel-exercise-for-premature-ejaculation | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(440),AI:when it comes to |
| 465 | 1627 | best-pelvic-floor-exercises-to-strengthen-muscle | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(417),AI:when it comes to |
| 452 | 2006 | pelvic-floor-exercises-for-pregnant-women | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_BOTTOM_LINE,INT(1),EM(436) |
| 445 | 4568 | how-to-last-longer-in-bed-10-tips-for-success | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(845),AI:when it comes to |
| 404 | 1902 | how-to-do-lateral-raises-muscles-worked-tips-tricks | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(273) |
| 367 | 1835 | hormone-type-6-diet-and-exercise-plan-how-to-balance-it-and-lose-weight | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(1),EM(294),AI:when it comes to |
| 262 | 5944 | best-5-breathing-exercises-to-lower-blood-pressure | BODY_IMG,WP_BLOCKS,NO_FAQ,INT(0),NO_EXT,EM(1722) |
| 111 | 1917 | best-jump-rope-top-picks-for-speed-crossfit-boxing-beginners | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(396) |
| 46 | 245 | how-to-automate-your-morning-routine-with-cheap-smart-devices | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,TINY(245),INT(0),NO_EXT,EM(101) |
| 37 | 1630 | 10-fitness-gadgets-that-actually-sync-with-apple-health-and-google-fit | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(293) |
| 28 | 1162 | best-smart-home-gym-equipment-for-small-apartments | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1162),INT(0),NO_EXT,EM(190) |
| 25 | 1656 | 10-minute-morning-fitness-routine-for-busy-professional | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(291) |
| 1 | 1410 | walking-pad-vs-treadmill-which-is-better-for-a-home-office | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1410),INT(0),NO_EXT,EM(232) |

## Tier B - expand (stub-length, under 800 words)

315 posts are under 800 words; 315 of them also carry editor block markup. These read as thin to readers and to AI answer engines.

| id | words | slug | flags |
|---|---|---|---|
| 46 | 245 | how-to-automate-your-morning-routine-with-cheap-smart-devices | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,TINY(245),INT(0),NO_EXT,EM(101) |
| 54 | 275 | best-budget-wireless-earbuds-that-rival-airpods | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,TINY(275),INT(0),NO_EXT,EM(89) |
| 1958 | 343 | best-hiking-boots-of-waterproof-broken-in-fast | WP_BLOCKS,NO_FAQ,TINY(343),INT(0),NO_EXT,EM(19) |
| 1370 | 372 | best-desk-setup-gadgets-productivity-upgrades | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(372),INT(0),NO_EXT,EM(54) |
| 1274 | 379 | best-gifts-for-dad-practical-and-cool | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(379),INT(0),NO_EXT,EM(58),AI:when it comes to |
| 66 | 384 | 25-life-hacks-using-gadgets-you-already-own | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,TINY(384),INT(0),NO_EXT,EM(153) |
| 1534 | 432 | best-phones-of-the-ultimate-buying-guide | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(432),INT(0),NO_EXT,EM(62) |
| 1476 | 432 | best-epilators-smooth-skin-at-home | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(432),INT(0),NO_EXT,EM(62) |
| 1420 | 432 | best-conditioners-damaged-hair-fixes | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(432),INT(0),NO_EXT,EM(62) |
| 1408 | 432 | best-makeup-foundation-concealer-and-more | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(432),INT(0),NO_EXT,EM(62) |
| 1380 | 432 | best-toners-hydrating-and-exfoliating-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(432),INT(0),NO_EXT,EM(62) |
| 1540 | 433 | iphone-vs-android-which-is-better | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(433),INT(0),NO_EXT,EM(62) |
| 1523 | 433 | earbuds-vs-headphones-which-should-you-buy | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(433),INT(0),NO_EXT,EM(62) |
| 1398 | 440 | double-cleansing-explained-is-it-worth-it | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(440),INT(0),NO_EXT,EM(62) |
| 1584 | 443 | best-dog-shampoos-for-itchy-skin-of-vet-approved | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(443),INT(0),NO_EXT,EM(78) |
| 1545 | 445 | best-noise-cancelling-headphones | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1539 | 445 | best-android-phones-of-ranked | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1516 | 445 | best-alarm-clocks-of-smart-and-sunrise-options | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1512 | 445 | best-podcast-microphones-of-usb-mics-for-beginners | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1511 | 445 | best-gaming-headsets-of-wireless-and-wired | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1504 | 445 | best-waterproof-speakers-of-pool-and-beach-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1478 | 445 | best-facial-steamers-at-home-spa-sessions | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1468 | 445 | best-derma-rollers-do-microneedling-pens-work | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1464 | 445 | best-microcurrent-devices-at-home-face-lifting | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1452 | 445 | best-hair-brushes-detangling-and-blowout-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1450 | 445 | best-hair-masks-deep-repair-treatments | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1448 | 445 | best-dry-shampoos-refresh-without-washing | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1446 | 445 | best-leave-in-conditioners | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1444 | 445 | best-hair-oils-coconut-argan-and-rosemary | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1439 | 445 | best-dht-blocking-shampoos-do-they-work | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1432 | 445 | best-electric-shavers-foil-vs-rotary | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1430 | 445 | best-beard-trimmers-precision-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1426 | 445 | best-curling-irons-wands-and-clamps | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1424 | 445 | best-hair-straighteners-flat-irons-ranked | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1422 | 445 | best-hair-dryers-ionic-and-fast-drying-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1414 | 445 | best-cleansing-balms-first-step-cleansers | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1412 | 445 | best-setting-sprays-makeup-that-lasts-all-day | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1410 | 445 | best-makeup-brushes-starter-sets-ranked | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1406 | 445 | best-lip-balms-hydrating-and-tinted-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1404 | 445 | best-hand-creams-winter-proof-hydration | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1400 | 445 | how-to-choose-a-moisturizer-beginners-guide | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1394 | 445 | best-drugstore-skincare-under-20-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1386 | 445 | best-acne-treatments-otc-products-that-work | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1384 | 445 | best-face-masks-sheet-clay-and-gel | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1382 | 445 | best-eye-creams-dark-circles-and-puffiness | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1376 | 445 | best-niacinamide-serums-pores-and-oil-control | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1302 | 445 | how-to-choose-a-smartwatch-buyers-guide | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1298 | 445 | best-personalized-gifts-custom-tech-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1296 | 445 | best-stocking-stuffers-under-20-tech | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1290 | 445 | best-housewarming-gifts-smart-home-edition | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1282 | 445 | best-christmas-gifts-early-buying-guide | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(445),INT(0),NO_EXT,EM(62) |
| 1416 | 446 | skincare-mistakes-to-avoid-15-errors-that-ruin-your-skin | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(446),INT(0),NO_EXT,EM(62) |
| 1334 | 446 | electric-toothbrush-vs-manual-dentist-approved-answer | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(446),INT(0),NO_EXT,EM(62) |
| 1326 | 446 | silk-pillowcase-vs-cotton-which-is-better-for-skin-and-hair-silk | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(446),INT(0),NO_EXT,EM(62) |
| 1316 | 446 | treadmill-vs-walking-pad-which-should-you-buy | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(446),INT(0),NO_EXT,EM(62) |
| 416 | 446 | when-is-the-best-time-to-exercise | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(446),INT(0),NO_EXT,EM(94),AI:game-changer,when it comes to |
| 1776 | 449 | best-car-interior-cleaners | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(449),INT(0),NO_EXT,EM(2) |
| 1530 | 451 | best-earbuds-for-calls-of-microphone-quality-ranked | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(451),INT(0),NO_EXT,EM(62) |
| 1390 | 451 | best-skincare-for-men-simple-routines-that-work | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(451),INT(0),NO_EXT,EM(62) |
| 1294 | 451 | best-gifts-for-couples-shared-experiences | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(451),INT(0),NO_EXT,EM(62) |
| 1270 | 451 | best-gifts-for-homebodies-smart-home-lovers | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(451),INT(0),NO_EXT,EM(62) |
| 1268 | 451 | best-gifts-for-gamers | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(451),INT(0),NO_EXT,EM(62) |
| 1264 | 451 | best-gifts-for-runners | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(451),INT(0),NO_EXT,EM(62) |
| 1260 | 451 | best-gifts-for-women-beauty-and-wellness | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(451),INT(0),NO_EXT,EM(62) |
| 1258 | 451 | best-gifts-for-men-tech-and-fitness-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(451),INT(0),NO_EXT,EM(62) |
| 1442 | 452 | how-to-stop-hair-loss-15-science-backed-tips | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(452),INT(0),NO_EXT,EM(62) |
| 1304 | 452 | how-to-choose-running-shoes-step-by-step-guide | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(452),INT(0),NO_EXT,EM(62) |
| 1524 | 453 | active-noise-cancelling-explained-how-anc-works | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(453),INT(0),NO_EXT,EM(62) |
| 1458 | 457 | red-light-therapy-for-skin-benefits-risks-and-devices | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(457),INT(0),NO_EXT,EM(62) |
| 1535 | 458 | best-phones-under-500-of-flagship-features-mid-price | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(458),INT(0),NO_EXT,EM(62) |
| 1508 | 458 | best-soundbars-under-300-of-budget-home-theater | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(458),INT(0),NO_EXT,EM(62) |
| 1484 | 458 | best-portable-beauty-devices-of-travel-friendly-tech | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(458),INT(0),NO_EXT,EM(62) |
| 1482 | 458 | best-smart-makeup-mirrors-lighted-and-smart | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(458),INT(0),NO_EXT,EM(62) |
| 1466 | 458 | best-high-frequency-facial-devices | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(458),INT(0),NO_EXT,EM(62) |
| 1462 | 458 | best-facial-cleansing-brushes-sonic-and-silicone | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(458),INT(0),NO_EXT,EM(62) |
| 1456 | 458 | best-led-face-masks-red-light-therapy-at-home | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(458),INT(0),NO_EXT,EM(62) |
| 1436 | 458 | best-hair-growth-products-serums-and-supplements | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(458),INT(0),NO_EXT,EM(62) |
| 1434 | 458 | best-mens-grooming-kits-all-in-one-sets | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(458),INT(0),NO_EXT,EM(62) |
| 1392 | 458 | best-korean-skincare-products-k-beauty-guide | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(458),INT(0),NO_EXT,EM(62) |
| 1374 | 458 | best-hyaluronic-acid-serums-hydration-heroes | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(458),INT(0),NO_EXT,EM(62) |

_...plus 235 more, see the machine-readable file._

## Tier C - 800-1599 words (worth expanding to 1800+)

111 posts between 800 and 1199 words, 159 between 1200 and 1599.

| id | words | slug | flags |
|---|---|---|---|
| 703 | 817 | 20-best-bodyweight-exercises-for-a-full-body-workout-bodyweight | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(817),INT(0),NO_EXT,EM(130) |
| 1356 | 835 | best-streaming-devices-roku-fire-stick-and-apple-tv | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(835),INT(0),NO_EXT,EM(66) |
| 783 | 845 | how-to-use-a-massage-gun-attachments-settings-and-mistakes-use | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(845),INT(0),NO_EXT,EM(106) |
| 345 | 859 | how-long-you-should-wait-to-exercise-after-tooth-extraction | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(859),INT(0),NO_EXT,EM(234) |
| 1496 | 873 | best-earbuds-for-running-of-sweatproof-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(873),INT(0),NO_EXT,EM(76),AI:when it comes to |
| 1230 | 886 | best-steam-mops-hard-floor-cleaning | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(886),INT(0),NO_EXT,EM(102) |
| 1246 | 923 | best-smart-kitchen-appliances-connected-cooking | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(923),INT(0),NO_EXT,EM(82) |
| 1216 | 931 | best-skincare-routine-for-beginners | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(931),INT(0),NO_EXT,EM(134) |
| 1148 | 950 | best-food-processors | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(950),INT(0),NO_EXT,EM(116) |
| 1158 | 963 | best-coffee-makers-drip-pour-over-espresso | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(963),INT(0),NO_EXT,EM(118) |
| 1088 | 964 | best-smart-door-locks-with-cameras-all-in-one | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(964),INT(0),NO_EXT,EM(103) |
| 384 | 973 | kegel-exercises-for-men-benefits-and-how-to-do-them | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,SHORT(973),NO_EXT,EM(228) |
| 1002 | 975 | best-selfie-sticks-and-tripods | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(975),INT(0),NO_EXT,EM(114) |
| 1132 | 988 | best-ai-gadgets-devices-that-earn-their-place | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(988),INT(0),NO_EXT,EM(115) |
| 2560 | 992 | best-electric-bikes-for-seniors | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(992),INT(0),NO_EXT,EM(66) |
| 950 | 994 | best-camera-phones-photography-powerhouses | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(994),INT(0),NO_EXT,EM(106) |
| 1224 | 997 | best-handheld-vacuums-cars-and-quick-messes | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(997),INT(0),NO_EXT,EM(118) |
| 954 | 1001 | best-battery-life-phones-all-day-users | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1001),INT(0),NO_EXT,EM(106) |
| 990 | 1002 | best-magsafe-accessories-wallets-chargers-mounts | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1002),INT(0),NO_EXT,EM(122) |
| 968 | 1008 | best-posture-correctors-braces-and-trainers | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1008),INT(0),NO_EXT,EM(101) |
| 52 | 1008 | smart-led-strip-lights-the-only-buying-guide-you-need | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1008),INT(0),EM(269),AI:game-changer |
| 1238 | 1013 | best-portable-monitors-for-work-and-travel | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1013),INT(0),NO_EXT,EM(76) |
| 910 | 1019 | what-is-matter-and-thread-smart-home-protocols-explained | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1019),INT(0),NO_EXT,EM(103) |
| 976 | 1020 | best-smart-home-devices-that-actually-save-you-money | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1020),INT(0),NO_EXT,EM(110) |
| 1134 | 1022 | best-air-fryer-accessories-must-have-upgrades | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1022),INT(0),NO_EXT,EM(110) |
| 1042 | 1025 | best-outdoor-security-cameras-weatherproof-options | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1025),INT(0),NO_EXT,EM(117) |
| 1144 | 1027 | best-ai-photo-editors-background-removal-and-upscaling | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1027),INT(0),NO_EXT,EM(114) |
| 1120 | 1033 | best-night-vision-security-cameras-color-night-vision | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1033),INT(0),NO_EXT,EM(118) |
| 701 | 1036 | how-to-start-calisthenics-as-a-beginner | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1036),INT(0),NO_EXT,EM(118) |
| 1006 | 1045 | best-smart-beds-and-adjustable-bases | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1045),INT(0),NO_EXT,EM(106) |
| 1200 | 1046 | will-ai-replace-content-writers-honest-answer | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1046),INT(0),NO_EXT,EM(128) |
| 1074 | 1046 | best-2-in-1-laptops-laptop-and-tablet-in-one | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1046),INT(0),NO_EXT,EM(122) |
| 510 | 1047 | kegel-exercise-benefits-for-men | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,SHORT(1047),INT(0),NO_EXT,EM(144) |
| 1210 | 1053 | best-ai-translation-devices-talk-in-any-language | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1053),INT(0),NO_EXT,EM(120) |
| 68 | 1057 | smart-kitchen-gadgets-that-save-5-hours-a-week | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1057),INT(0),NO_EXT,EM(170) |
| 486 | 1059 | how-to-do-kegel-exercises-to-tighten-pelvic-floor-muscles | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,SHORT(1059),INT(0),NO_EXT,EM(264) |
| 1222 | 1065 | best-skincare-products-for-every-skin-type | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1065),INT(0),NO_EXT,EM(144) |
| 1160 | 1067 | best-ai-glasses-smart-glasses-compared | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1067),INT(0),NO_EXT,EM(121) |
| 1018 | 1067 | smart-home-mistakes-to-avoid-12-common-setup-errors | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1067),INT(0),NO_EXT,EM(92) |
| 1198 | 1068 | best-e-readers-kindle-kobo-and-boox-compared | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(1068),INT(0),NO_EXT,EM(84) |
| 916 | 1206 | best-smart-home-devices-for-apartments-space-saving-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1206),INT(0),NO_EXT,EM(156) |
| 1136 | 1208 | best-ai-writing-tools-free-and-paid-compared | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1208),INT(0),NO_EXT,EM(165) |
| 625 | 1208 | best-compact-home-gym-equipment-for-small-spaces | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1208),INT(0),NO_EXT,EM(150) |
| 1114 | 1210 | how-to-choose-a-security-camera-complete-buyers-guide | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1210),INT(0),NO_EXT,EM(131) |
| 1240 | 1216 | best-vitamin-c-serums-brightening-drugstore-to-luxury | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1216),INT(0),NO_EXT,EM(140) |
| 1122 | 1217 | best-external-hard-drives-backup-solutions | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1217),INT(0),NO_EXT,EM(127) |
| 1140 | 1220 | best-ai-tools-for-content-creators | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1220),INT(0),NO_EXT,EM(152) |
| 960 | 1221 | best-small-phones-compact-flagships | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1221),INT(0),NO_EXT,EM(102) |
| 907 | 1222 | best-smart-home-hubs-matter-and-thread-explained | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1222),INT(0),NO_EXT,EM(156) |
| 1196 | 1223 | best-cutting-boards-wood-bamboo-and-plastic | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1223),INT(0),NO_EXT,EM(132) |
| 1036 | 1224 | best-budget-laptops-under-500 | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1224),INT(0),NO_EXT,EM(110) |
| 803 | 1225 | cold-plunge-vs-sauna-which-recovery-method-is-better | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1225),INT(0),NO_EXT,EM(126) |
| 474 | 1228 | what-are-kegel-exercises-and-how-do-you-do-them | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,THIN(1228),INT(0),NO_EXT,EM(260) |
| 1128 | 1230 | best-air-fryers-tested-and-ranked | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1230),INT(0),NO_EXT,EM(137) |
| 922 | 1230 | best-mattresses-for-back-pain | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1230),INT(0),NO_EXT,EM(107) |
| 627 | 1231 | best-home-gym-equipment-for-beginners | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1231),INT(0),NO_EXT,EM(150) |
| 432 | 1232 | reverse-kegel-for-men-to-strengthen-pelvic-floor-muscles | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,THIN(1232),INT(0),NO_EXT,EM(302),AI:when it comes to |
| 1226 | 1235 | best-projectors-for-home-theater-and-outdoor-movies | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1235),INT(0),NO_EXT,EM(118) |
| 1106 | 1236 | best-laptop-stands-ergonomic-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1236),INT(0),NO_EXT,EM(118) |
| 623 | 1237 | best-home-gym-equipment-under-500 | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1237),INT(0),NO_EXT,EM(150) |
| 1194 | 1238 | best-smart-home-ai-hubs-on-device-ai-explained | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1238),INT(0),NO_EXT,EM(138) |
| 1082 | 1239 | best-rechargeable-batteries-save-money-less-waste | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1239),INT(0),NO_EXT,EM(132) |
| 970 | 1241 | alexa-vs-google-home-vs-apple-homekit-which-ecosystem | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1241),INT(0),NO_EXT,EM(120) |
| 1050 | 1243 | best-gaming-laptops-budget-to-enthusiast | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1243),INT(0),NO_EXT,EM(134) |
| 438 | 1243 | kegel-balls-uses-and-benefits | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,THIN(1243),INT(0),NO_EXT,EM(374),AI:in conclusion,when it comes to |
| 1086 | 1246 | best-led-light-bulbs-energy-savings-explained | WP_BLOCKS,NO_FAQ,THIN(1246),INT(0),NO_EXT,EM(118) |
| 1096 | 1247 | best-4k-monitors-color-accurate-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1247),INT(0),NO_EXT,EM(131) |
| 924 | 1250 | best-memory-foam-mattresses-budget-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1250),INT(0),NO_EXT,EM(107) |
| 1190 | 1253 | best-knife-sets-chefs-knives-that-last | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1253),INT(0),NO_EXT,EM(118) |
| 809 | 1253 | does-stretching-before-exercise-prevent-injury | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1253),INT(0),NO_EXT,EM(124) |
| 1110 | 1256 | best-air-quality-monitors-know-your-indoor-air | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1256),INT(0),NO_EXT,EM(134) |
| 1130 | 1259 | best-hidden-cameras-for-home-monitoring | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1259),INT(0),NO_EXT,EM(113) |
| 1010 | 1261 | best-phone-gimbals-smooth-video-on-the-go | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1261),INT(0),NO_EXT,EM(146) |
| 633 | 1262 | best-sandbags-for-functional-strength-training | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1262),INT(0),NO_EXT,EM(150) |
| 847 | 1263 | best-fitness-trackers-for-seniors-easy-to-use | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1263),INT(0),NO_EXT,EM(141) |
| 621 | 1264 | best-treadmills-under-1000 | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1264),INT(0),NO_EXT,EM(150) |
| 1204 | 1265 | best-robot-vacuums-with-ai-obstacle-avoidance | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1265),INT(0),NO_EXT,EM(146) |
| 795 | 1268 | how-to-fix-tight-hips-10-mobility-exercises-that-work-fix | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1268),INT(0),NO_EXT,EM(125) |
| 1062 | 1271 | macbook-air-vs-macbook-pro-which-should-you-buy | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1271),INT(0),NO_EXT,EM(142) |
| 978 | 1271 | best-tablets-for-students-notes-and-study | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1271),INT(0),NO_EXT,EM(136) |

## Tier D - structure alignment on otherwise solid posts

247 posts are 1200+ words but lack a FAQ block or the bottom-line section.

| id | words | slug | flags |
|---|---|---|---|
| 262 | 5944 | best-5-breathing-exercises-to-lower-blood-pressure | BODY_IMG,WP_BLOCKS,NO_FAQ,INT(0),NO_EXT,EM(1722) |
| 521 | 4820 | kegel-exercise-to-strengthen-pelvic-floor-muscles | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(962) |
| 5827 | 4778 | breathing-exercises-to-lower-blood-pressure | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(1),EM(1748) |
| 445 | 4568 | how-to-last-longer-in-bed-10-tips-for-success | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(845),AI:when it comes to |
| 283 | 3557 | compound-exercises-for-legs-and-glutes-boost-up-lower-body | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(510),AI:when it comes to |
| 498 | 3171 | kegel-exercises-benefits-sexually-for-males | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(472),AI:in conclusion,when it comes to |
| 315 | 3055 | crunches-exercise-benefits-guides-tricks-and-technique | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(566),AI:delve,in conclusion |
| 324 | 3050 | 20-best-compound-back-exercises-build-a-wider-stronger-back | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(1),NO_EXT,EM(458),AI:delve,when it comes to |
| 342 | 2896 | compound-exercises-ultimate-powerhouse-for-building-muscle | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(926),AI:when it comes to |
| 393 | 2879 | wall-pilates-exercises-to-improve-your-posture-and-balance-quickly | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(498),AI:when it comes to |
| 232 | 2830 | bird-dog-exercise-muscles-worked-to-build-a-strong-foundation | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(447) |
| 6034 | 2809 | best-fitness-trackers-for-every-goal-and-budget | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(814) |
| 425 | 2773 | how-to-use-ben-wa-balls | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,NO_EXT,EM(483),AI:when it comes to |
| 307 | 2672 | best-calisthenics-ab-exercises-for-a-sculpted-core | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(354),AI:testament,when it comes to |
| 292 | 2545 | top-compound-pull-exercises-to-boost-back-and-bicep-strength | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(478),AI:when it comes to |
| 1960 | 2471 | best-hiking-socks-prevent-blisters-merino-wool | WP_BLOCKS,NO_FAQ,NO_EXT,EM(161) |
| 677 | 2439 | 30-day-home-workout-plan-for-beginners-no-equipment-needed-day | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(259) |
| 237 | 2350 | plank-exercises-for-belly-fat | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(418) |
| 279 | 2307 | tricep-compound-exercises-to-boost-your-arm-strength | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(362),AI:delve,in conclusion |
| 254 | 2303 | sciatica-physical-exercise-powerful-exercises-for-recovery | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(290),AI:game-changer,when it comes to |
| 1070 | 2266 | best-compost-bins-indoor-and-countertop-options | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(394) |
| 295 | 2239 | best-compound-exercises-you-can-do-at-home | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(346) |
| 310 | 2180 | resistance-band-exercises-for-legs-and-glutes | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(306) |
| 286 | 2179 | compound-exercises-to-power-up-your-shoulder | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(346),AI:when it comes to |
| 905 | 2167 | best-smart-sensors-motion-door-leak-and-more | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(202) |
| 377 | 2154 | 15-dumbbell-lat-exercises-to-sculpt-your-back-at-home | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(287),AI:when it comes to |
| 259 | 2118 | how-breathing-exercises-can-help-reduce-anxiety | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(1),NO_EXT,EM(354) |
| 289 | 2116 | compound-exercises-for-abs-to-build-a-strong-core | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(346) |
| 513 | 2108 | kegel-exercise-benefits-a-comprehensive-guide | BODY_IMG,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE |
| 972 | 2095 | best-budget-tablets-under-200 | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(296) |
| 879 | 2075 | best-smart-bulbs-color-white-and-budget-options | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(154) |
| 501 | 2066 | kegel-exercises-for-pregnant-women | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(512) |
| 1954 | 2041 | best-trekking-poles-of-carbon-vs-aluminum | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,NO_EXT,EM(112) |
| 248 | 2037 | toe-taps-exercise-to-enhance-coordination-and-agility | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(1),NO_EXT,EM(366),AI:delve |
| 452 | 2006 | pelvic-floor-exercises-for-pregnant-women | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_BOTTOM_LINE,INT(1),EM(436) |
| 407 | 2005 | best-lateral-raise-machines-and-how-to-use-them | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(650),AI:delve,when it comes to |
| 938 | 1986 | how-to-fall-asleep-fast-15-proven-techniques | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(151) |
| 240 | 1976 | weightlifting-belt-for-women-to-strengthen-and-power | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(366),AI:game-changer,when it comes to |
| 897 | 1973 | best-smart-security-cameras-indoor-and-outdoor | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(180) |
| 477 | 1967 | pelvic-floor-exercises | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(496) |
| 891 | 1961 | best-smart-thermostats-save-money-on-energy-bills | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(255) |
| 304 | 1957 | how-breathing-exercise-tools-can-enhance-your-well-being | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(1),NO_EXT,EM(274),AI:when it comes to |
| 899 | 1938 | best-smart-lights-for-full-room-lighting-setup | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(168) |
| 111 | 1917 | best-jump-rope-top-picks-for-speed-crossfit-boxing-beginners | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(396) |
| 404 | 1902 | how-to-do-lateral-raises-muscles-worked-tips-tricks | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(273) |
| 361 | 1881 | best-mushroom-gummies-review | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(294),AI:in conclusion |
| 339 | 1859 | how-kegel-exercises-can-supercharge-male-sexual-performance | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(308),AI:when it comes to |
| 396 | 1847 | arm-trimmers | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(326),AI:when it comes to |
| 6288 | 1843 | best-bluetooth-trackers | WP_BLOCKS,NO_FAQ,EM(174) |
| 468 | 1838 | kegel-exercise-for-premature-ejaculation | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(440),AI:when it comes to |

## Tier E - humanizer only (em dashes / AI phrasing)

53 posts contain obvious AI-tell phrases. Em dashes appear in 746 posts, usually from the older factory style.

| id | words | slug | flags |
|---|---|---|---|
| 2572 | 484 | ring-doorbell-vs-nest-doorbell | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(484),INT(0),NO_EXT,EM(62),AI:when it comes to |
| 1496 | 873 | best-earbuds-for-running-of-sweatproof-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,SHORT(873),INT(0),NO_EXT,EM(76),AI:when it comes to |
| 1494 | 635 | best-wireless-earbuds-of-tested-and-ranked | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,TINY(635),INT(0),NO_EXT,EM(62),AI:when it comes to |
| 1354 | 745 | best-sd-cards-for-cameras-and-drones | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(745),INT(0),NO_EXT,EM(78),AI:when it comes to |
| 1276 | 643 | best-gifts-for-mom-thoughtful-picks | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(643),INT(0),NO_EXT,EM(78),AI:when it comes to |
| 1274 | 379 | best-gifts-for-dad-practical-and-cool | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(379),INT(0),NO_EXT,EM(58),AI:when it comes to |
| 1248 | 489 | best-breakfast-gadgets-egg-cookers-and-pancake-makers | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(489),INT(0),NO_EXT,EM(68),AI:when it comes to |
| 1242 | 785 | clothes-steamer-vs-iron-which-is-better | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(785),INT(0),NO_EXT,EM(74),AI:delve,when it comes to |
| 507 | 1809 | kegel-exercises-benefit-sexually-guides-tips-and-tricks | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(452),AI:in conclusion |
| 498 | 3171 | kegel-exercises-benefits-sexually-for-males | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(472),AI:in conclusion,when it comes to |
| 468 | 1838 | kegel-exercise-for-premature-ejaculation | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(440),AI:when it comes to |
| 465 | 1627 | best-pelvic-floor-exercises-to-strengthen-muscle | BODY_IMG,WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(417),AI:when it comes to |
| 438 | 1243 | kegel-balls-uses-and-benefits | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,THIN(1243),INT(0),NO_EXT,EM(374),AI:in conclusion,when it comes to |
| 432 | 1232 | reverse-kegel-for-men-to-strengthen-pelvic-floor-muscles | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,THIN(1232),INT(0),NO_EXT,EM(302),AI:when it comes to |
| 428 | 1664 | how-to-prevent-kegel8-side-effects-tips-tricks | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(382),AI:when it comes to |
| 425 | 2773 | how-to-use-ben-wa-balls | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,NO_EXT,EM(483),AI:when it comes to |
| 358 | 1441 | how-to-do-reverse-kegels-a-comprehensive-guide | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,THIN(1441),INT(1),NO_EXT,EM(370),AI:when it comes to |
| 348 | 1360 | reverse-kegels-for-men-relieve-pelvic-pain | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,THIN(1360),INT(0),NO_EXT,EM(438),AI:game-changer |
| 339 | 1859 | how-kegel-exercises-can-supercharge-male-sexual-performance | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(308),AI:when it comes to |
| 445 | 4568 | how-to-last-longer-in-bed-10-tips-for-success | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(845),AI:when it comes to |
| 416 | 446 | when-is-the-best-time-to-exercise | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,TINY(446),INT(0),NO_EXT,EM(94),AI:game-changer,when it comes to |
| 410 | 1701 | what-is-a-plank-exercise-how-to-do-them | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(454),AI:when it comes to |
| 407 | 2005 | best-lateral-raise-machines-and-how-to-use-them | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(650),AI:delve,when it comes to |
| 401 | 1722 | quad-band-exercises | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(266),AI:game-changer |
| 396 | 1847 | arm-trimmers | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(326),AI:when it comes to |
| 393 | 2879 | wall-pilates-exercises-to-improve-your-posture-and-balance-quickly | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(498),AI:when it comes to |
| 390 | 1814 | mini-treadmills-benefits-features-and-reviews | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(302),AI:delve |
| 387 | 1520 | clamshell-exercise-strengthen-your-hips-and-knees | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,THIN(1520),INT(0),NO_EXT,EM(290),AI:when it comes to |
| 377 | 2154 | 15-dumbbell-lat-exercises-to-sculpt-your-back-at-home | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(287),AI:when it comes to |
| 367 | 1835 | hormone-type-6-diet-and-exercise-plan-how-to-balance-it-and-lose-weight | BODY_IMG,WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(1),EM(294),AI:when it comes to |
| 361 | 1881 | best-mushroom-gummies-review | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(294),AI:in conclusion |
| 342 | 2896 | compound-exercises-ultimate-powerhouse-for-building-muscle | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),EM(926),AI:when it comes to |
| 336 | 1733 | effective-5-standing-exercises-for-lower-abs | WP_BLOCKS,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(258),AI:game-changer,when it comes to |
| 330 | 1741 | compound-ab-exercises-build-a-strong-core-and-sculpt | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(314),AI:when it comes to |
| 324 | 3050 | 20-best-compound-back-exercises-build-a-wider-stronger-back | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(1),NO_EXT,EM(458),AI:delve,when it comes to |
| 321 | 1639 | cable-exercises-for-chest-to-sculpting-powerful-body | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(266),AI:game-changer,when it comes to |
| 318 | 1597 | shoulder-pulley-exercises-to-prevent-shoulder-injuries | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,THIN(1597),INT(0),NO_EXT,EM(258),AI:when it comes to |
| 315 | 3055 | crunches-exercise-benefits-guides-tricks-and-technique | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(566),AI:delve,in conclusion |
| 307 | 2672 | best-calisthenics-ab-exercises-for-a-sculpted-core | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(0),NO_EXT,EM(354),AI:testament,when it comes to |
| 304 | 1957 | how-breathing-exercise-tools-can-enhance-your-well-being | WP_BLOCKS,NO_TABLE,NO_FAQ,NO_BOTTOM_LINE,INT(1),NO_EXT,EM(274),AI:when it comes to |


## Work completed 2026-11-20

Backdated content (2 posts):
- id 361 best-mushroom-gummies-review: dropped three 2023 references (heading, intro promise,
  closing), repaired 6 broken apostrophes.
- id 513 kegel-exercise-benefits-a-comprehensive-guide: title no longer says "in 2023";
  matching internal link text updated.
Both verified: block/image/table/link counts unchanged, slug/status/date/featured media untouched.

Humanizer sweep (all 764 published posts, single process):
- real em dashes: 3,140 occurrences across 274 posts -> 0
- curly quotes: 4,205 occurrences across 465 posts -> 0
- AI-tell phrases ("when it comes to", "game-changer", "delve", "in conclusion",
  "landscape of", "testament"): 97 occurrences across 53 posts -> 0
- literal mojibake u2019/u2013/u2014/u0026/u00b0: 184 occurrences across 78 posts -> 0
  (3 remaining "&" sequences are JSON escapes inside Gutenberg block attributes;
  WordPress re-encodes them on save and the front-end renders "&" correctly.)
Verification: 0 structure mismatches (images, block count, tables, details, FAQ wrapper,
links all identical before/after). Backups per post in content/backup/humanizer/.
