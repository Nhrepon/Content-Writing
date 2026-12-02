#!/usr/bin/env python3
"""SEO audit for Smart Life Hubs.
Audits EVERY published post (on-page factors) + site-level technical layer
(robots, sitemap, indexing, canonical, structure). Writes seo_report.json and
prints a prioritized human-readable summary.

Usage: python seo_checker.py   (run in background; reads/writes files)
"""
import base64, html, json, os, re, sys, time, urllib.request, urllib.parse
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
STOP = {"the","a","an","and","of","for","in","on","to","with","at","by","from","is","are","how","what","why","your","you","best","top","guide","vs","or","not","do","does","can","this","that","it","be","as","has","have","should","will","if"} 
YEARS = re.compile(r"\b(19|20)\d{2}\b")

def req(method, url, headers=None, timeout=60, retries=3, allow_http_error=False):
    h = dict(headers or {})
    r = urllib.request.Request(url, method=method, headers=h)
    for i in range(retries):
        try:
            with urllib.request.urlopen(r, timeout=timeout) as x:
                return x.getcode(), x.read().decode("utf-8", "replace"), dict(x.headers)
        except urllib.error.HTTPError as e:
            if allow_http_error:
                return e.code, e.read().decode("utf-8", "replace"), dict(e.headers)
            if e.code == 429 and i < retries - 1:
                time.sleep(6); continue
            raise
        except Exception as e:
            if i < retries - 1:
                time.sleep(3); continue
            raise

def api(path):
    code, body, _ = req("GET", SITE + path, headers={**UA, "Authorization": AUTH})
    return json.loads(body)

# ---------- fetch all published posts ----------
def fetch_all(endpoint):
    out = []; page = 1
    sep = "&" if "?" in endpoint else "?"
    while True:
        b = api(f"{endpoint}{sep}per_page=100&page={page}&context=edit")
        out.extend(b)
        if len(b) < 100:
            break
        page += 1; time.sleep(0.15)
    return out

posts = fetch_all("/wp-json/wp/v2/posts?status=publish")
pages = fetch_all("/wp-json/wp/v2/pages?status=publish")
cats = fetch_all("/wp-json/wp/v2/categories")

def strip_tags(t):
    t = re.sub(r"<[^>]+>", " ", t)
    return html.unescape(re.sub(r"\s+", " ", t)).strip()

def words(t):
    return re.findall(r"[a-z0-9']+", t.lower())

def focus_keyword(title, slug):
    # 2-3 meaningful words from title (not stopwords, not year), else slug
    tw = [w for w in words(title) if w not in STOP and not YEARS.search(w)]
    return " ".join(tw[:3]) or slug.replace("-", " ")

# ---------- per-post on-page analysis ----------
def analyze_post(p):
    title = strip_tags(p.get("title", {}).get("rendered", ""))
    slug = p.get("slug", "")
    excerpt = strip_tags(p.get("excerpt", {}).get("rendered", ""))
    content = p.get("content", {}).get("rendered", "") or ""
    text = strip_tags(content)
    wc = len(words(text))
    kw = focus_keyword(title, slug)
    kw_words = set(words(kw))
    # keyword in first 100 words
    first100 = " ".join(words(text)[:100])
    kw_in_intro = all(w in first100 for w in kw_words) if kw_words else False
    # headings
    h1 = len(re.findall(r"<h1[ >]", content, re.I))
    h2 = re.findall(r"<h2[^>]*>(.*?)</h2>", content, re.S)
    h3 = len(re.findall(r"<h3[ >]", content, re.I))
    kw_in_h2 = any(kw_words and all(w in strip_tags(x).lower() for w in kw_words) for x in h2)
    # images + alt
    imgs = re.findall(r"<img[^>]*>", content, re.I)
    imgs_missing_alt = sum(1 for im in imgs if "alt=" not in im)
    # links
    links = re.findall(r"<a[^>]*href=[\"']([^\"']+)[\"']", content, re.I)
    host = SITE.split("//")[1].split("/")[0]
    internal = [l for l in links if l.startswith("/") or (l.startswith("http") and host in l)]
    external = [l for l in links if l.startswith("http") and host not in l]
    # schema
    ld = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', content, re.S)
    schema_types = []
    for s in ld:
        try:
            j = json.loads(re.sub(r"<[^>]+>", "", s))
            schema_types.append(j.get("@type") if isinstance(j, dict) else [x.get("@type") for x in j if isinstance(x, dict)])
        except Exception:
            pass
    flat_types = set()
    for t in schema_types:
        if isinstance(t, list): flat_types.update(t)
        elif t: flat_types.add(t)
    # keyword density in content
    kc = sum(text.lower().count(w) for w in kw_words)
    density = round(100 * kc / max(1, wc), 1) if wc else 0
    featured = bool(p.get("featured_media"))
    return {
        "title": title, "slug": slug, "word_count": wc, "keyword": kw,
        "title_len": len(title), "excerpt_len": len(excerpt), "excerpt": excerpt,
        "kw_in_intro": kw_in_intro, "kw_in_h2": kw_in_h2,
        "h1": h1, "h2_count": len(h2), "h3": h3,
        "imgs": len(imgs), "imgs_missing_alt": imgs_missing_alt,
        "links": len(links), "internal": len(internal), "external": len(external),
        "schema_types": sorted(flat_types), "has_faq": "FAQPage" in flat_types,
        "has_article": any(t in ("Article","BlogPosting") for t in flat_types),
        "density": density, "featured": featured,
        "slug_words": len(slug.split("-")), "slug_has_year": bool(YEARS.search(slug)),
    }

results = [analyze_post(p) for p in posts]

# ---------- title / desc duplicates + issues ----------
title_counts = Counter(r["title"].lower() for r in results)
desc_counts = Counter(r["excerpt"].lower() for r in results)
def buckets(vals, lo, hi):
    return {"low": sum(1 for v in vals if v < lo), "ok": sum(1 for v in vals if lo <= v <= hi), "high": sum(1 for v in vals if v > hi)}

scores = []
for r in results:
    s = 100
    # penalties
    if not (30 <= r["title_len"] <= 65): s -= 10
    if not (90 <= r["excerpt_len"] <= 165): s -= 10
    if r["excerpt_len"] < 1: s -= 15
    if r["word_count"] < 300: s -= 20
    elif r["word_count"] < 600: s -= 8
    if r["h1"] > 1: s -= 8
    if r["h2_count"] == 0: s -= 6
    if not r["kw_in_intro"]: s -= 8
    if not r["kw_in_h2"]: s -= 5
    if not r["featured"]: s -= 10
    if r["imgs_missing_alt"] > 0: s -= min(8, r["imgs_missing_alt"])
    if r["internal"] == 0: s -= 8
    if not r["has_faq"]: s -= 6
    if not r["has_article"]: s -= 4
    if not (0.4 <= r["density"] <= 3.0): s -= 6
    if r["slug_has_year"]: s -= 0  # year in slug is fine here; note separately
    if r["slug_words"] > 14: s -= 4
    scores.append(max(0, min(100, s)))
    r["score"] = scores[-1]

avg_score = round(sum(scores) / len(scores), 1) if scores else 0

# ---------- site-level technical checks ----------
tech = {}
def clean_fetch(url):
    code, body, headers = req("GET", url, headers=UA, allow_http_error=True)
    return code, body, headers

# robots.txt
rc, robots_txt, _ = clean_fetch(SITE + "/robots.txt")
tech["robots"] = {"code": rc, "has_sitemap_line": "sitemap:" in robots_txt.lower(),
                  "sitemap_url": re.search(r"(?im)^sitemap:\s*(\S+)", robots_txt).group(1) if re.search(r"(?im)^sitemap:\s*(\S+)", robots_txt) else None}
# sitemap index (WP uses /wp-sitemap.xml or /sitemap_index.xml)
for sm in ["/wp-sitemap.xml", "/sitemap_index.xml", "/sitemap.xml"]:
    sc, sb, _ = clean_fetch(SITE + sm)
    if sc == 200:
        tech["sitemap"] = {"url": sm, "code": sc,
                           "has_post_sub": "post" in sb.lower() or "posts" in sb.lower(),
                           "body_len": len(sb)}
        # count child sitemaps
        child = re.findall(r"<loc>\s*([^<]+)\s*</loc>", sb)
        tech["sitemap"]["children"] = len(child)
        break
else:
    tech["sitemap"] = None
# a random 404
fc, _, _ = clean_fetch(SITE + "/this-url-should-not-exist-xyz123")
tech["missing_returns_404"] = fc == 404
# https
tech["https_ok"] = SITE.startswith("https://")

# sample public post pages -> rendered title, meta desc, canonical, h1, og, robots
sample = results[:20]
rendered = []
for r in sample:
    url = SITE + "/blog/" + r["slug"] + "/"
    code, body, _ = clean_fetch(url)
    t = re.search(r"<title[^>]*>(.*?)</title>", body, re.S)
    d = re.search(r'<meta[^>]*name="description"[^>]*content="([^"]*)"', body, re.I)
    can = re.search(r'<link[^>]*rel="canonical"[^>]*href="([^"]*)"', body, re.I)
    og = re.search(r'<meta[^>]*property="og:image"[^>]*content="([^"]*)"', body, re.I)
    noindex = re.search(r'<meta[^>]*name="robots"[^>]*content="([^"]*)"', body, re.I)
    h1c = len(re.findall(r"<h1[ >]", body, re.I))
    rendered.append({"slug": r["slug"], "code": code, "title_len": len(strip_tags(t.group(1))) if t else 0,
                     "has_desc": bool(d), "desc_len": len(d.group(1)) if d else 0,
                     "canonical": can.group(1) if can else None, "has_og_image": bool(og),
                     "h1": h1c, "noindex": noindex.group(1) if noindex else None})

# homepage + a category page
hcode, hb, _ = clean_fetch(SITE)
h_title = re.search(r"<title[^>]*>(.*?)</title>", hb, re.S)
h_desc = re.search(r'<meta[^>]*name="description"[^>]*content="([^"]*)"', hb, re.I)
tech["homepage"] = {"code": hcode, "title_len": len(strip_tags(h_title.group(1))) if h_title else 0,
                    "has_desc": bool(h_desc), "desc_len": len(h_desc.group(1)) if h_desc else 0,
                    "h1": len(re.findall(r"<h1[ >]", hb, re.I))}

# ---------- aggregate issue report ----------
def pct(n): return round(100.0 * n / len(results), 1) if results else 0
report = {
    "site": SITE, "posts_audited": len(results), "pages_audited": len(pages),
    "avg_score": avg_score,
    "per_post": results,
    "title_length": buckets([r["title_len"] for r in results], 30, 65),
    "desc_length": {"missing": sum(1 for r in results if r["excerpt_len"] < 1),
                    "short": sum(1 for r in results if 0 < r["excerpt_len"] < 90),
                    "long": sum(1 for r in results if r["excerpt_len"] > 165)},
    "duplicate_titles": {k: v for k, v in title_counts.items() if v > 1},
    "duplicate_descs": {k: v for k, v in desc_counts.items() if v > 1},
    "content_len": {"thin_lt300": sum(1 for r in results if r["word_count"] < 300),
                    "lt600": sum(1 for r in results if r["word_count"] < 600),
                    "ideal_600_1500": sum(1 for r in results if 600 <= r["word_count"] <= 1500),
                    "over_1500": sum(1 for r in results if r["word_count"] > 1500)},
    "headings": {"multi_h1": sum(1 for r in results if r["h1"] > 1), "no_h2": sum(1 for r in results if r["h2_count"] == 0)},
    "keyword": {"not_in_intro": sum(1 for r in results if not r["kw_in_intro"]),
                "not_in_h2": sum(1 for r in results if not r["kw_in_h2"]),
                "density_off": sum(1 for r in results if not (0.4 <= r["density"] <= 3.0))},
    "media": {"no_featured": sum(1 for r in results if not r["featured"]),
              "imgs_missing_alt": sum(1 for r in results if r["imgs_missing_alt"] > 0),
              "no_imgs_at_all": sum(1 for r in results if r["imgs"] == 0)},
    "schema": {"has_faq": sum(1 for r in results if r["has_faq"]),
               "has_article": sum(1 for r in results if r["has_article"]),
               "no_schema": sum(1 for r in results if not r["schema_types"])},
    "links": {"no_internal": sum(1 for r in results if r["internal"] == 0), "no_links": sum(1 for r in results if r["links"] == 0)},
    "slugs": {"long_gt14": sum(1 for r in results if r["slug_words"] > 14), "has_year": sum(1 for r in results if r["slug_has_year"])},
    "technical": tech,
    "rendered_sample": rendered,
}
json.dump(report, open(os.path.join(HERE, "seo_report.json"), "w"), ensure_ascii=False, indent=2)

# ---------- print summary ----------
print("=" * 70)
print("SEO AUDIT: %s" % SITE)
print("=" * 70)
print("Posts audited: %d | avg on-page score: %.1f / 100" % (len(results), avg_score))
print()
print("--- SITE/TECHNICAL ---")
t = tech
print("robots.txt: %s | sitemap line: %s" % ("OK" if t.get("robots",{}).get("code")==200 else "MISSING/err", t.get("robots",{}).get("has_sitemap_line")))
print("sitemap: %s" % (t.get("sitemap",{}).get("url") if t.get("sitemap") else "NOT FOUND"))
print("homepage: title_len=%s desc=%s h1=%s" % (t.get("homepage",{}).get("title_len"), t.get("homepage",{}).get("desc_len"), t.get("homepage",{}).get("h1")))
print("404 returns 404: %s | https: %s | og_image_present: %d/20 sample" % (t.get("missing_returns_404"), t.get("https_ok"), sum(1 for r in rendered if r.get("has_og_image"))))
print()
print("--- ON-PAGE ---")
r = report
print("Titles  : short/ok/long = %d/%d/%d | duplicates=%d" % (r["title_length"]["low"], r["title_length"]["ok"], r["title_length"]["high"], len(r["duplicate_titles"])))
print("Descs   : missing=%d short=%d long=%d | duplicate=%d" % (r["desc_length"]["missing"], r["desc_length"]["short"], r["desc_length"]["long"], len(r["duplicate_descs"])))
print("Content : <300=%d <600=%d ideal=%d >1500=%d | avg_words=%d" % (r["content_len"]["thin_lt300"], r["content_len"]["lt600"], r["content_len"]["ideal_600_1500"], r["content_len"]["over_1500"], int(sum(x["word_count"] for x in results)/max(1,len(results)))))
print("Headings: multi_h1=%d no_h2=%d" % (r["headings"]["multi_h1"], r["headings"]["no_h2"]))
print("Keyword : not_intro=%d not_h2=%d density_off=%d" % (r["keyword"]["not_in_intro"], r["keyword"]["not_in_h2"], r["keyword"]["density_off"]))
print("Media   : no_featured=%d missing_alt=%d no_img=%d" % (r["media"]["no_featured"], r["media"]["imgs_missing_alt"], r["media"]["no_imgs_at_all"]))
print("Schema  : faq=%d article=%d no_schema=%d | slug_year=%d slug_long=%d" % (r["schema"]["has_faq"], r["schema"]["has_article"], r["schema"]["no_schema"], r["slugs"]["has_year"], r["slugs"]["long_gt14"]))
print("Links   : no_internal=%d (out of %d)" % (r["links"]["no_internal"], len(results)))
print()
print("--- WORST 10 POSTS BY SCORE ---")
for x in sorted(results, key=lambda z: z["score"])[:10]:
    print("  %3d  %-45s %s" % (x["score"], x["title"][:45], "wc=%d" % x["word_count"]))
print()
print("Report saved to seo_report.json")
