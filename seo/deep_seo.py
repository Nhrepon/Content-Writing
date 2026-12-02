#!/usr/bin/env python3
"""Deep SEO checker for a single WordPress post.
Usage: python deep_seo.py <post_id_or_slug>   (e.g. python deep_seo.py 829)
Fetches the post + rendered page, audits on-page + technical + schema + readability,
prints a scored report with severity-tagged issues and a concrete ranking plan,
and saves deep_seo_<id>.json.
"""
import base64, html, json, math, os, re, sys, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
YEARS = re.compile(r"\b(19|20)\d{2}\b")
# keyword extraction (slug-based, skips descriptors/verbs/modifiers)
DESC = {"best","top","the","ultimate","complete","guide","guides","review","reviews","how","to","what","why","when","is","are","for","of","in","on","with","and","a","an","your","you","vs","or","not"}
VERBS = {"choose","pick","select","find","get","buy","use","do","make","build","stop","start","read","improve","boost","increase","reduce","lose","gain","extend","fix","prevent","avoid","wear","compare","clean"}
MODS = {"size","features","price","benefits","tips","guide","mistakes","review","comparison","how","why","what","which","much","best","top","ultimate","complete","comprehensive","side","effects","uses","driving","smart","advice","explained","unlocked","secrets","step","steps"}

def fetch(url, headers=None, timeout=60):
    h = dict(UA); h.update(headers or {})
    r = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(r, timeout=timeout) as x:
        return x.getcode(), x.read().decode("utf-8", "replace"), dict(x.headers)

def api(path):
    code, body, _ = fetch(SITE + path, {"Authorization": AUTH, "User-Agent": "curl/8.9.1"})
    return json.loads(body)

def strip(t): return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))).strip()
def words(t): return re.findall(r"[a-z0-9']+", t.lower())
def kw_slug(slug):
    toks = slug.replace("-", " ").split(); i = 0
    while i < len(toks) and (toks[i] in DESC or toks[i] in VERBS): i += 1
    out = []
    for t in toks[i:]:
        if t.isdigit() or YEARS.search(t):
            if out: break
            continue
        if t in MODS and out: break
        if t in DESC or t in VERBS: continue
        out.append(t)
        if len(out) >= 3: break
    return " ".join(out) or slug.replace("-", " ")
def syllables(w):
    w = w.lower(); v = re.findall(r"[aeiouy]+", w); return max(1, len(v))
def flesch(text):
    ss = re.split(r"[.!?]+", text); sents = [s for s in ss if s.strip()]
    ws = words(text)
    if not sents or not ws: return 0
    aws = len(ws) / max(1, len(sents)); spw = sum(syllables(w) for w in ws) / max(1, len(ws))
    return round(206.835 - 1.015 * aws - 84.6 * spw, 1)

usage = ("python deep_seo.py <post_id | slug | full-url>\n"
         "    e.g. python deep_seo.py 829\n"
         "         python deep_seo.py best-smart-makeup-mirrors-lighted-and-smart\n"
         "         python deep_seo.py https://smartlifehubs.nhrepon.com/blog/best-smart-makeup-mirrors-lighted-and-smart/")

def resolve_arg(arg):
    """Accept a post ID, a bare slug, or a full URL; return ('id'|'slug', value)."""
    arg = arg.strip()
    if arg.isdigit():
        return ("id", int(arg))
    if "://" in arg:
        arg = arg.split("://", 1)[1]                 # drop protocol
    if "/" in arg:
        arg = arg.split("/", 1)[1]                   # drop host (keep path after first /)
    arg = arg.split("?")[0].split("#")[0]            # drop query/fragment
    segs = [x for x in arg.split("/") if x]          # path segments
    slug = urllib.parse.unquote(segs[-1]) if segs else arg
    return ("slug", slug)

def main(arg):
    kind, val = resolve_arg(arg)
    if kind == "id":
        p = api(f"/wp-json/wp/v2/posts/{val}?context=edit")
        pid = p["id"]
    else:
        got = api(f"/wp-json/wp/v2/posts?slug={val}&context=edit")
        if not got:
            print("No post found for slug '%s'." % val)
            sys.exit(1)
        p = got[0]; pid = p["id"]

    title = strip(p.get("title", {}).get("rendered", ""))
    slug = p.get("slug", "")
    content = p.get("content", {}).get("rendered", "") or ""
    excerpt = strip(p.get("excerpt", {}).get("rendered", ""))
    cats = p.get("categories") or []
    tags = p.get("tags") or []
    featured = p.get("featured_media")
    link = p.get("link") or (SITE + "/blog/" + slug + "/")
    text = strip(content)
    kw = kw_slug(slug)
    kws = set(words(kw))

    # ---- fetch rendered public page ----
    rc, body, _ = fetch(link)
    def meta(name):
        m = re.search(r'<meta[^>]*name=["\']%s["\'][^>]*content=["\']([^"\']*)["\']' % name, body, re.I)
        return m.group(1) if m else None
    def prop(name):
        m = re.search(r'<meta[^>]*property=["\']%s["\'][^>]*content=["\']([^"\']*)["\']' % name, body, re.I)
        return m.group(1) if m else None
    title_tag = re.search(r"<title[^>]*>(.*?)</title>", body, re.S)
    title_tag = strip(title_tag.group(1)) if title_tag else ""
    # IMPORTANT: use the WP POST title (not the rendered tag, which adds the
    # theme's " | Site Name" brand suffix) for title-length/keyword checks.
    base_title = title
    meta_desc = meta("description")
    robots = meta("robots")
    canonical = re.search(r'<link[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']*)["\']', body, re.I)
    canonical = canonical.group(1) if canonical else None
    og_title = prop("og:title"); og_desc = prop("og:description"); og_img = prop("og:image")
    h1 = [strip(x) for x in re.findall(r"<h1[^>]*>(.*?)</h1>", body, re.I | re.S)]
    h2 = [strip(x) for x in re.findall(r"<h2[^>]*>(.*?)</h2>", body, re.I | re.S)]
    h3 = [strip(x) for x in re.findall(r"<h3[^>]*>(.*?)</h3>", body, re.I | re.S)]
    ld = re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', body, re.S)
    schema_types = []; faq_q = []; ld_valid = True
    def collect(node, out, faq_q):
        if isinstance(node, dict):
            t = node.get("@type")
            if isinstance(t, list): out.extend(t)
            elif t: out.append(t)
            if t == "FAQPage" and isinstance(node.get("mainEntity"), list):
                faq_q += [q.get("name") for q in node["mainEntity"] if isinstance(q, dict)]
            for v in node.values():
                collect(v, out, faq_q)
        elif isinstance(node, list):
            for v in node: collect(v, out, faq_q)
    for s in ld:
        try:
            j = json.loads(re.sub(r"<[^>]+>", "", s))
            collect(j, schema_types, faq_q)
        except Exception:
            ld_valid = False
    images = re.findall(r"<img[^>]*>", body, re.I)
    img_noalt = [im for im in images if "alt=" not in im.lower()]
    links = re.findall(r"<a[^>]*href=[\"']([^\"']+)[\"']", content, re.I)
    host = SITE.split("//")[1].split("/")[0]
    internal = [l for l in links if l.startswith("/") or (l.startswith("http") and host in l)]
    external = [l for l in links if l.startswith("http") and host not in l]
    sitemap_presence = None
    try:
        sc, sb, _ = fetch(SITE + "/sitemap.xml")
        sitemap_presence = slug in sb
    except Exception:
        pass

    # ---- derived checks ----
    first100 = " ".join(words(text)[:100]); last100 = " ".join(words(text)[-100:])
    kw_in_title = bool(kws and kws.issubset(set(words(base_title))))
    kw_in_slug = bool(kws and kws.issubset(set(words(slug))))
    kw_in_h1 = bool(h1 and kws and kws.issubset(set(words(h1[0]))))
    kw_in_h2 = bool(kws and any(kws.issubset(set(words(h))) for h in h2))
    kw_in_first = bool(kws and kws.issubset(set(words(first100))))
    kw_in_last = bool(kws and kws.issubset(set(words(last100))))
    kw_in_desc = bool(meta_desc and kws and kws.issubset(set(words(meta_desc))))
    total_words = len(words(text))
    density = round(100 * sum(min(text.lower().count(w), 2) for w in kws) / max(1, total_words), 2)
    wc_excerpt = len(words(excerpt))
    sublinks = len(re.findall(r"<a[^>]+", content))
    n_paras = len(re.findall(r"<p[^>]*>", content))
    fex = flesch(text)
    # featured image dims
    feat_dims = None
    if featured:
        try:
            m = api(f"/wp-json/wp/v2/media/{featured}")
            feat_dims = (m.get("media_details", {}).get("width"), m.get("media_details", {}).get("height"))
        except Exception:
            pass
    has_faq_block = bool(re.search(r"faq-group|bp-faq|class=[\"'][^\"']*faq", content, re.I))

    # ---- issues list ----
    issues = []
    def add(sev, cat, msg): issues.append({"sev": sev, "cat": cat, "msg": msg})
    # Title
    tl = len(base_title)
    add("ok" if 30 <= tl <= 65 else ("high" if tl < 20 or tl > 70 else "low"),
        "Title", f"Title length {tl} chars (target 30–65).")
    if not kw_in_title: add("high", "Title", f"Focus keyword '{kw}' not in the post title.")
    else:
        pos = base_title.lower().find(kw)
        if pos > 15: add("low", "Title", f"Keyword '{kw}' appears late in the title; front-load it (first ~5 words).")
    if "best" in title.lower() and len(kws) < 2: add("low", "Title", "Generic 'best' title; add the product/niche for a specific long-tail keyword.")
    # Meta desc
    if not meta_desc: add("high", "Meta desc", "No meta description — Google will auto-pick text.")
    elif len(words(meta_desc)) < 1 or len(meta_desc) < 50: add("high", "Meta desc", f"Meta description too short ({len(meta_desc)} chars) — use 120–160.")
    elif len(meta_desc) > 165: add("low", "Meta desc", f"Meta description long ({len(meta_desc)} chars) — trim to 120–160.")
    if not kw_in_desc: add("medium", "Meta desc", f"Focus keyword '{kw}' missing from meta description.")
    # URL
    if not kw_in_slug: add("medium", "URL", f"Focus keyword '{kw}' not in the URL/slug.")
    if len(slug) > 70: add("low", "URL", f"Slug long ({len(slug)} chars) — keep under ~60.")
    sw = [w for w in slug.split("-") if w in DESC]
    if len(slug.split("-")) > 12: add("low", "URL", f"Slug has {len(slug.split('-'))} words — shorten.")
    if YEARS.search(slug): add("low", "URL", "Slug contains a year — your evergreen rule says strip it (year in title is fine).")
    # Headings
    h1c = len(h1)
    if h1c == 0: add("high", "Headings", "No H1 on the rendered page (theme may inject it via title — verify).")
    elif h1c > 1: add("medium", "Headings", f"{h1c} H1s found — use exactly one.")
    if not kw_in_h1 and h1c == 1: add("medium", "Headings", f"Focus keyword '{kw}' not in the H1.")
    if len(h2) == 0: add("high", "Headings", "No H2 subheadings — break content into sections.")
    if not kw_in_h2: add("medium", "Headings", f"Focus keyword '{kw}' not in any H2 — use it in at least one section heading.")
    if h1c == 1 and h2 and len(h2) > 0: pass
    # Content
    if total_words < 400: add("high", "Content", f"Only {total_words} words — thin content ranks poorly; target 800+.")
    elif total_words < 800: add("low", "Content", f"{total_words} words — could go deeper; aim 800–2000 for competitive terms.")
    if not kw_in_first: add("medium", "Content", f"Keyword '{kw}' not in the first 100 words — put it in the intro.")
    if not kw_in_last: add("low", "Content", f"Keyword '{kw}' absent from the conclusion (last 100 words).")
    if not (0.4 <= density <= 2.5): add("low", "Content", f"Keyword density {density}% — aim ~0.5–2%; avoid stuffing.")
    if n_paras < 3: add("medium", "Content", "Very few paragraphs — break prose into short readable chunks.")
    if fex < 40: add("low", "Readability", f"Flesch {fex} — hard to read; shorten sentences.")
    elif fex > 80: add("low", "Readability", f"Flesch {fex} — very simple; ok for broad terms.")
    # Images
    if not images: add("low", "Images", "No images in body — add 1–2 for engagement/visual SEO.")
    if img_noalt: add("medium", "Images", f"{len(img_noalt)} image(s) missing alt text.")
    if not featured: add("medium", "Images", "No featured image set.")
    elif feat_dims and feat_dims[0] < 1200: add("low", "Images", f"Featured image is {feat_dims[0]}px wide — aim ≥1200px.")
    # Links
    if len(internal) == 0: add("high", "Links", "No internal links — add 3–5 to related posts.")
    elif len(internal) < 3: add("medium", "Links", f"Only {len(internal)} internal link(s) — add 3–5.")
    if len(external) == 0: add("low", "Links", "No external/inbound authority links — cite 1–2 high-authority sources.")
    # Schema
    if not schema_types: add("high", "Schema", "No structured data — add Article/BlogPosting + FAQPage schema for rich results.")
    else:
        if not any(t in ("Article", "BlogPosting") for t in schema_types): add("medium", "Schema", "Missing BlogPosting/Article schema.")
        if not any(t == "FAQPage" for t in schema_types): add("medium", "Schema", "Missing FAQPage schema (rich-result snippet potential).")
        if not ld_valid: add("high", "Schema", "One or more JSON-LD blocks are malformed — fix them.")
    if has_faq_block and not any(t == "FAQPage" for t in schema_types): add("low", "Schema", "FAQ block present but no FAQPage schema — your theme optimizer may add it.")
    # Technical
    if canonical and link and not canonical.rstrip("/") == link.rstrip("/"):
        add("low", "Technical", f"Canonical points to {canonical} rather than the post URL — check.")
    if robots and "noindex" in robots.lower(): add("high", "Technical", "Page has NOINDEX — it won't rank until removed.")
    if not og_title: add("low", "Social", "Missing og:title (social sharing).")
    if not og_img: add("low", "Social", "Missing og:image (social preview).")
    if sitemap_presence is False: add("medium", "Technical", "Post URL not found in the sitemap — may be excluded from crawl.")
    # Entities / topical
    kw_words_count = len(words(kw))
    if kw_words_count <= 1: add("low", "Keyword", f"Focus term '{kw}' is a single generic word — hard to rank; go long-tail (add an adjective/noun).")
    elif kw_words_count >= 4: add("low", "Keyword", f"Focus term '{kw}' is long — consider a tighter primary keyword.")

    # ---- score ----
    weight = {"ok": 0, "high": -8, "medium": -4, "low": -1.5}
    score = 100 + sum(weight[i["sev"]] for i in issues)
    score = max(0, min(100, round(score)))
    grade = "A" if score >= 90 else ("B" if score >= 78 else ("C" if score >= 62 else ("D" if score >= 45 else "F")))

    # ---- action plan ----
    title_sugg = base_title
    if not kw_in_title:
        title_sugg = f"{kw.title()} — {base_title}" if len(base_title) < 58 else f"{kw.title()} ({base_title})"
    desc_sugg = meta_desc or (excerpt if len(words(excerpt)) > 8 else f"Looking for {kw}? This guide covers the best options, key features, and what to avoid — so you can choose with confidence.")
    h2_outline = [h for h in h2][:6] or [f"What are {kw}?", f"Key features of {kw}", f"Best {kw}", f"Common mistakes to avoid", f"FAQ", f"The bottom line"]
    lsi = [kw]
    for w in ["guide", "review", "buying","tips","compare","faq","what","how","best","2026","benefits","features","avoid","works"]:
        if w not in lsi: lsi.append(w)

    has_blog = any(t in ("Article", "BlogPosting") for t in schema_types)
    has_faq_schema = "FAQPage" in schema_types
    if has_blog and has_faq_schema:
        schema_advice = "Schema is solid: BlogPosting + FAQPage already present. Keep it consistent."
    elif has_blog:
        schema_advice = "Add FAQPage schema (rely on your theme FAQ optimizer which converts the FAQ block)."
    else:
        schema_advice = "Add BlogPosting + FAQPage JSON-LD (or rely on your theme FAQ optimizer which converts the FAQ block)."
    report = {
        "post": {"id": pid, "title": title, "slug": slug, "url": link, "cats": cats, "tags": tags, "featured_media": featured},
        "focus_keyword": kw, "score": score, "grade": grade,
        "checks": {"title_len": tl, "meta_desc_len": len(meta_desc or ""), "word_count": total_words,
                   "density": density, "flesch": fex, "h1": h1c, "h2": len(h2), "h3": len(h3),
                   "internal_links": len(internal), "external_links": len(external),
                   "images": len(images), "images_missing_alt": len(img_noalt),
                   "schema_types": schema_types, "faq_questions": len(faq_q), "canonical": canonical,
                   "robots": robots, "og_image": bool(og_img), "featured_dims": feat_dims,
                   "in_sitemap": sitemap_presence},
        "issues": issues,
        "plan": {"title": title_sugg, "meta_desc": desc_sugg, "h2_outline": h2_outline,
                  "lsi_terms": lsi,
                  "internal_link_advice": f"Link to 3–5 related {kw} posts on the site; use varied descriptive anchor text (not exact-match only).",
                  "schema_advice": schema_advice},
    }
    out = os.path.join(HERE, f"deep_seo_{pid}.json")
    json.dump(report, open(out, "w"), ensure_ascii=False, indent=2)

    # ---- print ----
    print("=" * 66)
    print("DEEP SEO AUDIT: %s" % title)
    print("  id %s | %s" % (pid, link))
    print("=" * 66)
    print("FOCUS KEYWORD: %s" % kw)
    print("SCORE: %d/100 (%s)" % (score, grade))
    print("-" * 66)
    sev_order = {"high": "HIGH", "medium": "MEDIUM", "low": "LOW", "ok": "OK"}
    for i in sorted(issues, key=lambda x: {"high": 0, "medium": 1, "low": 2, "ok": 3}[x["sev"]]):
        print("  [%s] %-11s %s" % (sev_order[i["sev"]], i["cat"], i["msg"]))
    print("-" * 66)
    print("QUICK CHECK FIGURES:")
    print("  words=%d | density=%s%% | flesch=%s | H1=%d H2=%d H3=%d | int-links=%d ext-links=%d | imgs=%d (alt-miss=%d) | schema=%s" % (
        total_words, density, fex, h1c, len(h2), len(h3), len(internal), len(external),
        len(images), len(img_noalt), ",".join(sorted(set(schema_types))) or "NONE"))
    print("-" * 66)
    print("RANKING PLAN")
    print("  Suggested title: %s" % title_sugg)
    print("  Suggested meta description (%d chars):\n    %s" % (len(desc_sugg), desc_sugg))
    print("  H2 outline: %s" % " | ".join(h2_outline))
    print("  LSI / related terms: %s" % ", ".join(lsi))
    print("  Internal links: %s" % report["plan"]["internal_link_advice"])
    print("  Schema: %s" % report["plan"]["schema_advice"])
    print("-" * 66)
    print("Full JSON -> %s" % out)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(usage); sys.exit(1)
    main(sys.argv[1])
