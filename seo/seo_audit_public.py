#!/usr/bin/env python3
"""Public SEO audit via sitemap (no REST auth needed).
Fetches every rendered URL from sitemap.xml, extracts on-page signals,
scores each post with the same model as seo_checker.py, prints aggregate
rankings + suggestions. Writes seo_audit_public.json.
Usage: python seo_audit_public.py [--limit N]
"""
import html, json, re, sys, time, urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

HERE = ""
SITE = "https://smartlifehubs.com"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
STOP = {"the","a","an","and","of","for","in","on","to","with","at","by","from","is","are","how","what","why","your","you","best","top","guide","vs","or","not","do","does","can","this","that","it","be","as","has","have","should","will","if"}
YEARS = re.compile(r"\b(19|20)\d{2}\b")

def fetch(url, timeout=25):
    for i in range(2):
        try:
            x = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout)
            return url, x.getcode(), x.read().decode("utf-8", "replace")
        except Exception as e:
            if i == 1:
                return url, getattr(e, "code", None), ""

def strip_tags(t):
    t = re.sub(r"<[^>]+>", " ", t)
    return html.unescape(re.sub(r"\s+", " ", t)).strip()

def body_text(b):
    b = re.sub(r"<script.*?</script>", " ", b, flags=re.S | re.I)
    b = re.sub(r"<style.*?</style>", " ", b, flags=re.S | re.I)
    b = re.sub(r"<noscript.*?</noscript>", " ", b, flags=re.S | re.I)
    m = re.search(r"<body[^>]*>(.*?)</body>", b, flags=re.S | re.I)
    return strip_tags(m.group(1) if m else b)

def words(t):
    return re.findall(r"[a-z0-9']+", t.lower())

def focus_keyword(title, slug):
    tw = [w for w in words(title) if w not in STOP and not YEARS.search(w)]
    return " ".join(tw[:3]) or slug.replace("-", " ")

def analyze(url, b):
    slug = url.rstrip("/").split("/")[-1]
    tm = re.search(r"<title[^>]*>(.*?)</title>", b, re.S)
    title = strip_tags(tm.group(1)) if tm else ""
    title = re.sub(r"\s*[|\-–]\s*(Smart Life Hubs|smartlifehubs|SmartLifeHubs).*$", "", title, flags=re.I).strip()
    dm = re.search(r'<meta[^>]*name="description"[^>]*content="([^"]*)"', b, re.I)
    desc = html.unescape(dm.group(1)) if dm else ""
    can = re.search(r'<link[^>]*rel="canonical"[^>]*href="([^"]*)"', b, re.I)
    og = re.search(r'<meta[^>]*property="og:image"[^>]*content="([^"]*)"', b, re.I)
    text = body_text(b)
    wc = len(words(text))
    kw = focus_keyword(title, slug)
    kw_words = set(words(kw))
    first100 = " ".join(words(text)[:100])
    kw_in_intro = all(w in first100 for w in kw_words) if kw_words else False
    h1 = len(re.findall(r"<h1[ >]", b, re.I))
    h2 = re.findall(r"<h2[^>]*>(.*?)</h2>", b, re.S | re.I)
    h2c = [strip_tags(x).lower() for x in h2]
    kw_in_h2 = any(kw_words and all(w in x for w in kw_words) for x in h2c)
    imgs = re.findall(r"<img[^>]*>", b, re.I)
    imgs_missing_alt = sum(1 for im in imgs if not re.search(r'alt=["\']', im))
    links = re.findall(r'<a[^>]*href=["\']([^"\']+)["\']', b, re.I)
    host = SITE.split("//")[1]
    internal = [l for l in links if l.startswith("/") or (l.startswith("http") and host in l)]
    external = [l for l in links if l.startswith("http") and host not in l]
    ld = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', b, re.S)
    flat = set()
    for s in ld:
        for m in re.finditer(r'"@type"\s*:\s*"?([A-Za-z]+)"?', s):
            flat.add(m.group(1))
    kc = sum(text.lower().count(w) for w in kw_words)
    density = round(100 * kc / max(1, wc), 1) if wc else 0
    return {
        "url": url, "slug": slug, "title": title, "word_count": wc, "keyword": kw,
        "title_len": len(title), "desc_len": len(desc), "excerpt": desc[:160],
        "kw_in_intro": kw_in_intro, "kw_in_h2": kw_in_h2,
        "h1": h1, "h2_count": len(h2), "imgs": len(imgs), "imgs_missing_alt": imgs_missing_alt,
        "links": len(links), "internal": len(internal), "external": len(external),
        "schema_types": sorted(flat), "has_faq": "FAQPage" in flat, "has_article": any(t in ("Article", "BlogPosting") for t in flat),
        "has_og_image": bool(og), "canonical": can.group(1) if can else None,
        "density": density, "slug_words": len(slug.split("-")), "slug_has_year": bool(YEARS.search(slug)),
        "has_related_block": "Related reading" in b,
    }

def score(r):
    s = 100
    if not (30 <= r["title_len"] <= 65): s -= 10
    if not (90 <= r["desc_len"] <= 165): s -= 10
    if r["desc_len"] < 1: s -= 15
    if r["word_count"] < 300: s -= 20
    elif r["word_count"] < 600: s -= 8
    if r["h1"] > 1: s -= 8
    if r["h2_count"] == 0: s -= 6
    if not r["kw_in_intro"]: s -= 8
    if not r["kw_in_h2"]: s -= 5
    if not r["has_og_image"]: s -= 10
    if r["imgs_missing_alt"] > 0: s -= min(8, r["imgs_missing_alt"])
    if r["internal"] == 0: s -= 8
    if not r["has_faq"]: s -= 6
    if not r["has_article"]: s -= 4
    if not (0.4 <= r["density"] <= 3.0): s -= 6
    if r["slug_words"] > 14: s -= 4
    return max(0, min(100, s))

def main():
    limit = None
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    _, c, b = fetch(SITE + "/sitemap.xml")
    if c != 200:
        print("sitemap fetch failed:", c); return
    locs = re.findall(r"<loc>([^<]+)</loc>", b)
    urls = [l for l in locs if l.rstrip("/").split("/")[-1] != ""]
    if limit:
        urls = urls[:limit]
    print("Fetching %d URLs..." % len(urls), flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=12) as ex:
        res = list(ex.map(fetch, urls))
    fetched = [(u, c2, b2) for u, c2, b2 in res if c2 == 200]
    errs = [(u, c2) for u, c2, b2 in res if c2 != 200]
    rows = [analyze(u, b2) for u, c2, b2 in fetched]
    for r in rows:
        r["score"] = score(r)
    rows.sort(key=lambda x: -x["score"])
    avg = round(sum(r["score"] for r in rows) / len(rows), 1) if rows else 0
    dist = Counter(r["score"] // 10 * 10 for r in rows)
    def cnt(fn):
        return sum(1 for r in rows if fn(r))
    agg = {
        "fetched": len(rows), "errors": errs[:20], "avg_score": avg,
        "score_dist": {str(k): v for k, v in sorted(dist.items())},
        "title_off": cnt(lambda r: not (30 <= r["title_len"] <= 65)),
        "desc_missing": cnt(lambda r: r["desc_len"] < 1),
        "desc_short": cnt(lambda r: 0 < r["desc_len"] < 90),
        "desc_long": cnt(lambda r: r["desc_len"] > 165),
        "thin_lt300": cnt(lambda r: r["word_count"] < 300),
        "thin_lt600": cnt(lambda r: r["word_count"] < 600),
        "multi_h1": cnt(lambda r: r["h1"] > 1),
        "no_h2": cnt(lambda r: r["h2_count"] == 0),
        "kw_not_intro": cnt(lambda r: not r["kw_in_intro"]),
        "kw_not_h2": cnt(lambda r: not r["kw_in_h2"]),
        "density_off": cnt(lambda r: not (0.4 <= r["density"] <= 3.0)),
        "no_og": cnt(lambda r: not r["has_og_image"]),
        "img_missing_alt": cnt(lambda r: r["imgs_missing_alt"] > 0),
        "no_internal_link": cnt(lambda r: r["internal"] == 0),
        "no_faq": cnt(lambda r: not r["has_faq"]),
        "no_article": cnt(lambda r: not r["has_article"]),
        "slug_long": cnt(lambda r: r["slug_words"] > 14),
        "slug_year": cnt(lambda r: r["slug_has_year"]),
        "has_related_block": cnt(lambda r: r["has_related_block"]),
    }
    out = {"site": SITE, "audit": agg, "posts": rows}
    json.dump(out, open("seo_audit_public.json", "w"), ensure_ascii=False, indent=2)
    print("=" * 70)
    print("SEO AUDIT (public, sitemap-driven): %s" % SITE)
    print("=" * 70)
    print("Fetched %d/603 URLs, %d errors | avg score: %.1f/100 | %ds" % (len(rows), len(errs), avg, time.time() - t0))
    print("Score dist (bucket 0-100):", dict(sorted(dist.items())))
    print()
    print("--- ISSUE COUNTS (of %d) ---" % len(rows))
    for k in ("title_off", "desc_missing", "desc_short", "desc_long", "thin_lt300",
              "thin_lt600", "multi_h1", "no_h2", "kw_not_intro", "kw_not_h2",
              "density_off", "no_og", "img_missing_alt", "no_internal_link",
              "no_faq", "no_article", "slug_long", "slug_year", "has_related_block"):
        print("  %-18s %5d" % (k, agg[k]))
    print()
    print("--- WORST 15 POSTS ---")
    for r in rows[:15]:
        print("  %3d  %-46s wc=%d in=%d faq=%s" % (r["score"], (r["slug"] or r["title"])[:46], r["word_count"], r["internal"], r["has_faq"]))
    print()
    print("Report: seo_audit_public.json")
    print("Suggestions: see printed summary + rank list")

if __name__ == "__main__":
    main()