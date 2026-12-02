# Smart Life Hubs — SEO Plan (current-state audit)
Audit: 2026-09-13 (live scan, no auth) | Site: https://smartlifehubs.com/ | 603 sitemap URLs, all 200

## Healthy (verified live)
- robots.txt 200 + sitemap.xml present, 603 URLs flat
- Sample 15 rendered posts: all have title (30-65), meta desc, canonical, 1 H1, full schema (BlogPosting/FAQPage/Breadcrumb/Org/Person)
- kegel-era posts still render BlogPosting + 1 H1; 0 nhrepon links there
- No year-stamped slugs visible in sitemap

## Open issues (ranked)
1. 363 posts still carry "Related reading" block — restore from Sep 13 pass1 was interrupted (199/566 reverted). Site is 60/40 inconsistent.
2. 2 posts still link to subdomain: kegel8-side-effects-how-to-prevent-tips-tricks, kegel-exercise-to-strengthen-pelvic-floor-muscles
3. Homepage: 0 H1 tags
4. App password in wp_config.json = 401 dead — any write-side fix (restore finish, desc trim, relink) blocked until regenerated
5. From prior audit (pre-pass1): 14 thin posts <600w; ~10 broken "of" slugs; 125 posts keyword-missing-in-intro, 314 keyword-missing-in-H2 (low priority, content-editorial)

## Decisions needed
A. Related-reading blocks: keep or remove?
   - Keep (recommend): contextual internal links = P0 SEO value; 363 posts already have them, 199 reverted. Finish by re-adding to the 199.
   - Remove: finish the interrupted restore. Verify 0 blocks.
B. New app password from WP admin → Users → Profile → Application Passwords (fixes 401, unblocks all writes).

## Action plan (order)
1. [User] Regenerate app password; update wp_config.json. Verify auth: GET /wp-json/wp/v2/users/me → 200.
2. Resolve decision A. If keep: rerun fix_internal_links.py over 566 published (rebuilds blocks + excludes drafts). If remove: rerun restore_seo_pass1_reconstruct.py (removes blocks + swaps domain back). Dry-run first, then real.
3. Rewrite the 2 leftover nhrepon links → smartlifehubs.com (script, 2 hits).
4. Homepage H1: add single H1 to front page (theme/page edit).
5. Desc trim: 88 descs >165 chars → ~150 (fix_meta_desc.py, needs auth; safe mode first).
6. Thin posts <600w: expand 600-1000w or unpublish (editorial, buyer-keyword posts first).
7. Broken "of" slugs: e.g. best-automatic-pet-feeders-of-for-dogs-and-cats, best-android-phones-of-ranked → fix slug + 301/canonical (old URLs may have traffic).
8. Verify: rerun seo_checker.py + live spot-scan → target avg >85, 0 Related-block-inconsistency, 0 nhrepon links, homepage 1 H1.

## Ongoing
- Submit sitemap to GSC, request indexing
- Keep evergreen slugs (no years), draft-first publish, contextual internal links on new posts
- Off-page: backlinks (roundups, outreach) — biggest lever after internal structure