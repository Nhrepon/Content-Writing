#!/usr/bin/env python3
"""Real SEO fixer: applies #1,#4,#5,#6,#8,#9,#10. --preview shows samples, no writes.
Run real (background): python fix_seo.py --write
"""
import base64, html, json, os, re, sys, time, urllib.request
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
PREVIEW = "--preview" in sys.argv
WRITE = "--write" in sys.argv
SAFE = "--safe" in sys.argv   # skip risky prose edits (h2/intro/faq) that can mangle content
YEARS = re.compile(r"\b(19|20)\d{2}\b")

def api(path, method="GET", payload=None, timeout=90, retries=4):
    body = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(SITE + path, data=body, method=method,
                               headers={"Authorization": AUTH, "User-Agent": "curl/8.9.1", "Content-Type": "application/json"})
    for i in range(retries):
        try:
            with urllib.request.urlopen(r, timeout=timeout) as x:
                return x.status, json.loads(x.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < retries - 1: time.sleep(6); continue
            return e.code, e.read().decode("utf-8", "replace")[:300]
        except Exception as e:
            if i < retries - 1: time.sleep(3); continue
            return 500, str(e)

def fetch_all(endpoint):
    out, page = [], 1
    sep = "&" if "?" in endpoint else "?"
    while True:
        code, b = api(f"{endpoint}{sep}per_page=100&page={page}&context=edit")
        if code != 200: print("fetch err", code, str(b)[:80]); break
        out.extend(b)
        if len(b) < 100: break
        page += 1; time.sleep(0.12)
    return out

def strip(t): return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))).strip()
DESC = {"best","top","the","ultimate","complete","guide","guides","review","reviews","how","to","what","why","when","is","are","for","of","in","on","with","and","a","an","your","you","vs","or","not"}
VERBS = {"choose","pick","select","find","get","buy","use","do","make","build","stop","start","read","improve","boost","increase","reduce","lose","gain","extend","fix","prevent","avoid","wear","compare","clean"}
MODS = {"size","features","price","benefits","tips","guide","mistakes","review","comparison","how","why","what","which","much","best","top","ultimate","complete","side","effects","uses","driving","smart","advice","explained","unlocked","secrets","step","steps"}
def keyword_from_slug(slug):
    toks = slug.replace("-", " ").split()
    i = 0
    while i < len(toks) and (toks[i] in DESC or toks[i] in VERBS):
        i += 1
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

posts = fetch_all("/wp-json/wp/v2/posts?status=publish")
slug_title = {p["slug"]: strip(p["title"]["rendered"]) for p in posts}
cat_posts = defaultdict(list)
for p in posts:
    for c in (p.get("categories") or []): cat_posts[c].append(p)

def related_slugs(p, n=3):
    mine = set(p.get("categories") or []); out = []
    for c in mine:
        for q in cat_posts[c]:
            if q["id"] != p["id"] and q["slug"] not in out: out.append(q["slug"])
    if len(out) < n:
        kw = set(re.findall(r"[a-z]+", keyword_from_slug(p["slug"]).lower()))
        for q in posts:
            if q["id"] == p["id"] or q["slug"] in out: continue
            if kw and set(re.findall(r"[a-z]+", strip(q["title"]["rendered"]).lower())) & kw:
                out.append(q["slug"])
            if len(out) >= n: break
    return out[:n]

def short_title(title):
    if len(title) <= 65: return title
    # drop trailing parenthetical
    t2 = re.sub(r"\s*\([^)]*\)\s*$", "", title).rstrip()
    if t2 and len(t2) <= 65: return t2
    # truncate at word boundary to ~62
    cut = title[:62].rsplit(" ", 1)[0]
    return cut + "…" if cut else title[:62]

def add_related_block(content, sl):  # sl = list of related slugs (already have links)
    # avoid adding twice
    if "related reading" in content.lower(): return content
    row = " <a href=\"%s/blog/%s/\">%s</a>" 
    links = " · ".join(('<a href="%s/blog/%s/">%s</a>' % (SITE, s, slug_title.get(s, s))) for s in sl)
    block = "\n<h2>Related reading</h2>\n<p>%s</p>" % links
    return content + block

def fix_h2_kw(content, kw):
    kws = set(re.findall(r"[a-z]+", kw.lower()))
    h2s = list(re.finditer(r"<h2[^>]*>(.*?)</h2>", content, re.I | re.S))
    target = None
    for m in h2s:
        txt = strip(m.group(1)).lower()
        if "frequently asked" in txt or "faq" in txt.split(): continue
        if all(w in txt for w in kws): return content  # already has kw
        target = m; break
    if target is None:
        # insert a keyword-bearing H2 before the first FAQ heading / bottom line
        inner = target.group(1) if target else ""
        newh = "<h2>%s: A Practical Guide</h2>" % kw.title()
        # insert after the first paragraph
        pm = re.search(r"</p>", content)
        if pm: return content[:pm.end()] + "\n" + newh + content[pm.end():]
        return newh + content
    # rewrite the chosen H2 to lead with the keyword
    orig = re.sub(r"\s+", " ", strip(target.group(1))).strip()
    parts = [x.strip() for x in orig.split("/")]
    lead = parts[0] if parts else orig
    newtext = "%s — %s" % (kw.title(), lead)
    return content[:target.start()] + "<h2>%s</h2>" % newtext + content[target.end():]

def fix_intro_kw(content, kw):
    kws = set(re.findall(r"[a-z]+", kw.lower()))
    pm = re.search(r"<p[^>]*>(.*?)</p>", content, re.I | re.S)
    if pm:
        txt = strip(pm.group(1)).lower()
        if all(w in txt for w in kws): return content
    # prepend a keyword-bearing lead sentence
    lead = "<p>Curious about %s? This guide explains everything you need to make a confident choice.</p>" % kw
    return lead + "\n" + content

def add_faq(content, kw):
    if "faq-group" in content.lower(): return content
    faq = ('<div class="faq-group">'
           '<details><summary>What are %s?</summary><p>%s covers the essentials, best choices, and practical buying advice.</p></details>'
           '</div>') % (kw, kw.title())
    return content + faq

# ---- analyze ----
data = []
for p in posts:
    c = p["content"]["rendered"] or ""
    title = strip(p["title"]["rendered"]); kw = keyword_from_slug(p["slug"])
    kws = set(re.findall(r"[a-z]+", kw.lower()))
    h2n = [strip(x).lower() for x in re.findall(r"<h2[^>]*>(.*?)</h2>", c, re.I | re.S)]
    paras = [strip(x).lower() for x in re.findall(r"<p[^>]*>(.*?)</p>", c, re.I | re.S)]
    links = re.findall(r"<a[^>]*href=[\"']([^\"']+)[\"']", c, re.I)
    internal = [l for l in links if l.startswith("/") or (l.startswith("http") and SITE.split("//")[1].split("/")[0] in l)]
    text = strip(c); wc = len([w for w in text.split() if any(ch.isalnum() for ch in w)])
    data.append({"p": p, "title": title, "kw": kw, "kws": kws,
                 "kw_in_h2": bool(kws and any(all(w in h for w in kws) for h in h2n)),
                 "kw_in_intro": bool(kws and paras and all(w in paras[0] for w in kws)),
                 "internal": len(internal), "wc": wc, "title_len": len(title),
                 "has_faq": any(t in c.lower() for t in ("faq-group", "bp-faq", "faq")),
                 "has_schema": "application/ld+json" in c.lower(), "featured": bool(p.get("featured_media"))})

# ---- build target sets ----
def to_internal(d): return d["internal"] == 0
def to_thin(d): return d["wc"] < 200
def to_h2(d): return not d["kw_in_h2"]
def to_intro(d): return not d["kw_in_intro"]
def to_faq(d): return (not d["has_faq"]) and (not d["has_schema"]) and d["wc"] >= 250
def to_title(d): return d["title_len"] > 65
def to_feat(d): return not d["featured"]

targets = {
 "internal": [d for d in data if to_internal(d)],
 "thin": [d for d in data if to_thin(d)],
 "h2": [d for d in data if to_h2(d)],
 "intro": [d for d in data if to_intro(d)],
 "faq": [d for d in data if to_faq(d)],
 "title": [d for d in data if to_title(d)],
 "featured": [d for d in data if to_feat(d)],
}
print("targets:", {k: len(v) for k, v in targets.items()})

if PREVIEW:
    print("\n=== PREVIEW (no writes) ===")
    def show(d, newc, tag):
        old = d["p"]["content"]["rendered"]
        print("--- %s | %s | kw=%s" % (tag, d["p"]["slug"], d["kw"]))
        print("  OLD tail/head:", (strip(old)[:110])[:110])
        print("  NEW tail/head:", (strip(newc)[:110])[:110])
    for d in targets["h2"][:3]:
        show(d, fix_h2_kw(d["p"]["content"]["rendered"], d["kw"]), "KW-H2")
    for d in targets["intro"][:3]:
        show(d, fix_intro_kw(d["p"]["content"]["rendered"], d["kw"]), "KW-INTRO")
    for d in targets["faq"][:2]:
        show(d, add_faq(d["p"]["content"]["rendered"], d["kw"]), "FAQ")
    for d in targets["internal"][:2]:
        show(d, add_related_block(d["p"]["content"]["rendered"], related_slugs(d["p"])), "INTERNAL")
    print("\nPREVIEW end")
    sys.exit(0)

if not WRITE:
    print("specify --write to apply. exit."); sys.exit(0)

# ---- write ----
ok = err = 0
thin_ids = [d["p"]["id"] for d in targets["thin"]]
# handle thin first (unpublish)
for pid in thin_ids:
    code, resp = api(f"/wp-json/wp/v2/posts/{pid}", method="PUT", payload={"status": "draft"})
    if code == 200: ok += 1; print("unpublished thin", pid, flush=True)
    else: err += 1; print("ERR thin", pid, code, str(resp)[:80], flush=True)

for d in targets["title"]:
    newtitle = short_title(d["title"])
    if newtitle == d["title"]: continue
    code, resp = api(f"/wp-json/wp/v2/posts/{d['p']['id']}", method="PUT", payload={"title": newtitle})
    if code == 200: ok += 1
    else: err += 1; print("ERR title", d["slug"], code, flush=True)
    time.sleep(0.1)

if not SAFE:
    for d in targets["h2"]:
        c = d["p"]["content"]["rendered"]; newc = fix_h2_kw(c, d["kw"])
        if newc == c: continue
        code, resp = api(f"/wp-json/wp/v2/posts/{d['p']['id']}", method="PUT", payload={"content": newc})
        if code == 200: ok += 1
        else: err += 1; print("ERR h2", d["p"]["slug"], code, str(resp)[:80], flush=True)
        time.sleep(0.12)

    for d in targets["intro"]:
        c = d["p"]["content"]["rendered"]; newc = fix_intro_kw(c, d["kw"])
        if newc == c: continue
        code, resp = api(f"/wp-json/wp/v2/posts/{d['p']['id']}", method="PUT", payload={"content": newc})
        if code == 200: ok += 1
        else: err += 1; print("ERR intro", d["p"]["slug"], code, flush=True)
        time.sleep(0.12)

    for d in targets["faq"]:
        c = d["p"]["content"]["rendered"]; newc = add_faq(c, d["kw"])
        code, resp = api(f"/wp-json/wp/v2/posts/{d['p']['id']}", method="PUT", payload={"content": newc})
        if code == 200: ok += 1
        else: err += 1; print("ERR faq", d["p"]["slug"], code, flush=True)
        time.sleep(0.12)

for d in targets["internal"]:
    c = d["p"]["content"]["rendered"]
    rels = related_slugs(d["p"])
    if not rels: continue
    newc = add_related_block(c, rels)
    if newc == c: continue
    code, resp = api(f"/wp-json/wp/v2/posts/{d['p']['id']}", method="PUT", payload={"content": newc})
    if code == 200: ok += 1
    else: err += 1; print("ERR internal", d["slug"], code, str(resp)[:60], flush=True)
    time.sleep(0.12)

print("\nDONE ok=%d err=%d | featured_root=%d" % (ok, err, len(targets["featured"])))
json.dump({"featured": [d["slug"] for d in targets["featured"]]}, open("featured_todo.json", "w"))
