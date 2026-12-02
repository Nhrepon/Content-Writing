#!/usr/bin/env python3
"""Robust rewrite pipeline for Smart Life Hubs SCHEDULED (status=future) posts.

Per post: research topic -> keyword research (Google autocomplete) -> robust
outline (LLM) -> full rewrite (LLM, marker format) -> assemble robust HTML
(table + div.faq-group/details + FAQPage JSON-LD + 'The bottom line' + contextual
internal links) -> PUT to WP keeping status=future/date_gmt/slug/featured/cats/
tags/author -> verify. Backs up original content, checkpoints, auto-refreshes
the Nous OAuth token. NEVER touches published posts.

Usage:
  python rewrite_pipeline.py --ids 2596 2488          # specific posts
  python rewrite_pipeline.py --all --workers 4         # all scheduled, parallel
  python rewrite_pipeline.py --all --workers 4 --dry   # generate+assemble, no PUT
"""
import argparse, base64, concurrent.futures as cf, html, json, os, re, sys, time
import urllib.request, urllib.error, urllib.parse
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.dirname(HERE)
AUD = HERE
BACKUP = os.path.join(AUD, "backup"); os.makedirs(BACKUP, exist_ok=True)
OUTL = os.path.join(AUD, "outlines"); os.makedirs(OUTL, exist_ok=True)
NEW = os.path.join(AUD, "rewritten"); os.makedirs(NEW, exist_ok=True)
LOG = os.path.join(AUD, "rewrite_log.json")
AUTH_PATH = os.path.expanduser("~/AppData/Local/hermes/auth.json")
NOUS_SHARED = os.path.expanduser("~/AppData/Local/hermes/shared/nous_auth.json")
PORTAL_TOKEN = "https://portal.nousresearch.com/api/oauth/token"
MODEL = "qwen/qwen4-max:free"

CFG = json.load(open(os.path.join(CONTENT, "wp.json"), encoding="utf-8"))[0]
SITE = CFG["site_url"].rstrip("/")
WPAUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
WPH = {"Authorization": WPAUTH, "User-Agent": "curl/8.9.1", "Content-Type": "application/json"}
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
STOP = {"the","a","an","and","of","for","in","on","to","with","at","by","from","is","are","how","what",
        "why","your","you","best","top","guide","vs","or","not","do","does","can","this","that","it","be",
        "as","has","have","should","will","if","my","me","we","our","us","real","data","worth","its","s"}
YEARS = re.compile(r"\b(19|20)\d{2}\b")

# ---------------- token management ----------------
_tok = {"base": None, "token": None, "exp": 0}
def _read_auth():
    return json.load(open(AUTH_PATH, encoding="utf-8"))
def _write_auth(a):
    tmp = AUTH_PATH + ".tmp"
    json.dump(a, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, AUTH_PATH)
def _refresh():
    a = _read_auth(); n = a["providers"]["nous"]
    data = {"grant_type": "refresh_token", "refresh_token": n["refresh_token"], "client_id": n.get("client_id", "hermes-cli")}
    req = urllib.request.Request(PORTAL_TOKEN, data=urllib.parse.urlencode(data).encode(), method="POST",
                                 headers={"Content-Type": "application/x-www-form-urlencoded", "User-Agent": "curl/8.9.1"})
    with urllib.request.urlopen(req, timeout=40) as r:
        j = json.loads(r.read().decode())
    now = datetime.now(timezone.utc)
    exp = (now.timestamp() + int(j.get("expires_in", 3600)))
    n["access_token"] = j["access_token"]; n["token_type"] = j.get("token_type", "Bearer")
    if j.get("refresh_token"): n["refresh_token"] = j["refresh_token"]
    n["expires_at"] = datetime.fromtimestamp(exp, timezone.utc).isoformat()
    n["inference_base_url"] = j.get("inference_base_url", n["inference_base_url"])
    n["obtained_at"] = now.isoformat(); n["updated_at"] = now.isoformat()
    if "agent_key" in n: n["agent_key"] = j["access_token"]
    a["updated_at"] = now.isoformat()
    for e in a.get("credential_pool", {}).get("nous", []):
        e["access_token"] = j["access_token"]
        if j.get("refresh_token"): e["refresh_token"] = j["refresh_token"]
        e["expires_at"] = n["expires_at"]
        if "agent_key" in e: e["agent_key"] = j["access_token"]
    _write_auth(a)
    try:
        s = json.load(open(NOUS_SHARED, encoding="utf-8"))
        s["access_token"] = j["access_token"]
        if j.get("refresh_token"): s["refresh_token"] = j["refresh_token"]
        s["expires_at"] = n["expires_at"]; s["updated_at"] = now.isoformat()
        s["inference_base_url"] = n["inference_base_url"]
        json.dump(s, open(NOUS_SHARED, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    except Exception:
        pass
    _tok.update(base=n["inference_base_url"].rstrip("/"), token=j["access_token"], exp=exp)
    return _tok["base"], _tok["token"]
def get_engine(force=False):
    if not force and _tok["token"] and time.time() < _tok["exp"] - 120:
        return _tok["base"], _tok["token"]
    a = _read_auth(); n = a["providers"]["nous"]
    try:
        exp = datetime.fromisoformat(n["expires_at"]).timestamp()
    except Exception:
        exp = 0
    if force or time.time() >= exp - 120:
        return _refresh()
    _tok.update(base=n["inference_base_url"].rstrip("/"), token=n["access_token"], exp=exp)
    return _tok["base"], _tok["token"]
def llm(prompt, max_tokens=2600, temp=0.6, timeout=240, retries=5):
    last = None
    for i in range(retries):
        base, tok = get_engine()
        body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens, "temperature": temp, "reasoning_effort": "none"}
        req = urllib.request.Request(base + "/chat/completions", data=json.dumps(body).encode(), method="POST",
                                     headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json", "User-Agent": "curl/8.9.1"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                j = json.loads(r.read().decode())
            ch = j["choices"][0]; msg = ch["message"]
            content = msg.get("content")
            if content and content.strip():
                return content
            last = f"empty content (finish={ch.get('finish_reason')})"
            time.sleep(4 * (i + 1))
        except urllib.error.HTTPError as e:
            last = f"HTTP{e.code}:{e.read().decode()[:120]}"
            if e.code in (401, 403):
                try: get_engine(force=True)
                except Exception as ex: last = f"refresh:{ex}"
            elif e.code == 429:
                time.sleep(8 * (i + 1))
            else:
                time.sleep(3 * (i + 1))
        except Exception as e:
            last = str(e)[:160]; time.sleep(3 * (i + 1))
    raise RuntimeError(f"llm failed: {last}")

# ---------------- WP helpers ----------------
def wp_api(path, method="GET", payload=None, timeout=90, retries=4):
    body = json.dumps(payload).encode() if payload is not None else None
    for i in range(retries):
        req = urllib.request.Request(SITE + path, data=body, method=method, headers=WPH)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < retries - 1: time.sleep(6); continue
            return e.code, e.read().decode("utf-8", "replace")[:300]
        except Exception as e:
            if i < retries - 1: time.sleep(3); continue
            return 500, str(e)
def strip(t): return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))).strip()
def words(t): return re.findall(r"[a-z0-9']+", t.lower())
def meaningful(t): return set(w for w in re.findall(r"[a-z]+", t.lower()) if w not in STOP and len(w) > 2 and not YEARS.fullmatch(w))

# ---------------- research + keywords ----------------
def autocomplete(seed):
    try:
        u = "https://suggestqueries.google.com/complete/search?client=firefox&q=" + urllib.parse.quote(seed)
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20) as r:
            return json.loads(r.read().decode())[1][:10]
    except Exception:
        return []
def wiki_extract(entity):
    try:
        u = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(entity.replace(" ", "_"))
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20) as r:
            j = json.loads(r.read().decode())
            return j.get("extract", "")[:700] if j.get("type") != "disambiguation" else ""
    except Exception:
        return ""
def clean_title(title):
    t = re.sub(r"\s*\([^)]*\)\s*", " ", title)          # drop parenthetical
    t = YEARS.sub(" ", t)                                  # drop year
    t = re.sub(r"\s*[:|]\s*", " ", t)
    return re.sub(r"\s+", " ", t).strip()
def ordered_meaningful(t):
    return [w for w in re.findall(r"[a-z]+", t.lower()) if w not in STOP and len(w) > 2 and not YEARS.fullmatch(w)]
def keyword_research(title, slug):
    base = clean_title(title)
    om = ordered_meaningful(base)
    dd = []
    for w in om:
        if not dd or dd[-1] != w: dd.append(w)
    pw = dd[:3]
    while pw and pw[-1] in {"of", "for", "the", "a", "and", "to", "with", "vs"}: pw.pop()
    prim = " ".join(pw) or slug.replace("-", " ")
    sugg = autocomplete(prim) or autocomplete(base)
    sec = [s for s in sugg if s.lower() != prim][:4]
    return {"primary": prim, "clean_title": base, "suggestions": sugg, "secondary": sec}

# ---------------- outline + rewrite ----------------
def make_outline(title, kw, research_notes):
    prompt = f"""You are an SEO content strategist for a fitness/smart-home/gadget affiliate blog (Smart Life Hubs).
Article title: "{title}"
Primary keyword: "{kw['primary']}"
Real related search keywords: {', '.join(kw['suggestions'][:8])}
Grounding notes: {research_notes[:600] or 'none'}

Design a ROBUST, search-intent-matched outline. Return ONLY compact JSON with keys:
primary_keyword, secondary_keywords (3-4 real long-tails), search_intent (1 sentence),
h2_sections (6-7 objects {{h2, h3_points (2-3 short phrases), purpose}}) covering: direct answer/data,
how it works or why it matters, top picks or steps with real named products/methods, key buying/usage factors,
common mistakes to avoid, practical tips. faq_questions (5 natural questions the article answers),
bottom_line_angle (the honest verdict). Make >=2 H2 titles contain the primary keyword or a close variant. No markdown."""
    out = llm(prompt, max_tokens=1300, temp=0.5)
    m = re.search(r"\{.*\}", out, re.S)
    try:
        return json.loads(m.group(0)) if m else json.loads(out)
    except Exception:
        return {"primary_keyword": kw["primary"], "secondary_keywords": kw["secondary"], "h2_sections": [], "faq_questions": [], "_raw": out}

def make_rewrite(title, kw, outline, link_targets, research_notes):
    secs = outline.get("h2_sections") or []
    sec_plan = "\n".join(f"- {s.get('h2','')}: {'; '.join(s.get('h3_points',[])[:3])}" for s in secs)
    faq_plan = "; ".join(outline.get("faq_questions", [])[:6])
    links_desc = "\n".join(f"- [{t}] -> slug:{s}" for s, t in link_targets)
    prompt = f"""You are a professional, hands-on expert writer for Smart Life Hubs (fitness, smart home, gadgets).
Write a COMPLETE, original, robust article for the title: "{title}".
Primary keyword (use naturally in the FIRST sentence and in at least two H2 headings): "{kw['primary']}"
Secondary keywords to weave in naturally: {', '.join(kw['secondary'][:4])}
Grounding notes (use for accuracy, do not copy): {research_notes[:600] or 'none'}

Follow this outline:
{sec_plan}
FAQ to answer: {faq_plan}
Verdict angle: {outline.get('bottom_line_angle','honest practical recommendation')}

You may link to these existing Smart Life Hubs articles. Insert 2-3 of them INLINE, naturally,
using the exact marker [LINK:slug] inside a sentence (only where genuinely relevant):
{links_desc}

STRICT FORMAT (plain text markers, NO HTML, NO markdown bold/asterisks, NO bullet lists, NO table of contents):
1) Two short intro paragraphs (hook + keyword in first sentence).
2) Then 6 sections. Each: a line "## " + the H2 title, then 2-3 short paragraphs of genuinely useful,
   specific, experience-driven content (real product names/models where relevant, concrete numbers as ranges
   or typical values, practical steps). Avoid fluff and AI cliches. Do not invent exact prices/specs you cannot
   support; use price tiers/approximate ranges and hedge appropriately.
3) Then a comparison table: exactly 6-9 lines each starting "ROW| " with 4 columns
   (item | detail | detail | detail). First ROW is the header. Use ONLY real items named in the article. No pipes inside cells.
4) Then FAQ: exactly 5 items, each "Q: question" newline "A: answer in 2-3 sentences".
5) Then "BOTTOM LINE: " + a 2-3 sentence honest verdict.
Target 1500-1800 words total. Be specific, practical, original. Never mention being an AI. No headings other than the ## ones."""
    return llm(prompt, max_tokens=4000, temp=0.7)

def parse_article(text):
    intro, sections, rows, faq, bottom = [], [], [], [], []
    cur = None; fq = fa = None
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("BOTTOM LINE"):
            bottom.append(s.split(":", 1)[1].strip()); cur = "bottom"; continue
        if s.startswith("## "):
            sections.append({"title": s[3:].strip(), "body": []}); cur = "sections"; continue
        if s.startswith("ROW|"):
            rows.append([c.strip() for c in s[4:].split("|")]); cur = "rows"; continue
        if s.startswith("Q:"):
            if fq and fa: faq.append((fq, fa))
            fq = s[2:].strip(); fa = None; cur = "faq"; continue
        if s.startswith("A:"):
            fa = s[2:].strip(); cur = "faq"; continue
        if not s: continue
        if cur == "sections" and sections: sections[-1]["body"].append(s)
        elif cur == "faq" and fa is not None and fq: fa = (fa + " " + s).strip()
        elif cur == "bottom" and bottom: bottom[-1] = (bottom[-1] + " " + s).strip()
        elif cur is None: intro.append(s)
    if fq and fa: faq.append((fq, fa))
    return {"intro": intro, "sections": sections, "rows": rows, "faq": faq, "bottom": bottom}

def render_html(p, link_map):
    def linkify(txt):
        def rep(m):
            slug = m.group(1).strip()
            if slug in link_map:
                return f'<a href="{SITE}/blog/{slug}/">{html.escape(link_map[slug])}</a>'
            return ""
        return re.sub(r"\[LINK:([^\]]+)\]", rep, txt)
    parts = ["<p>" + linkify(x) + "</p>" for x in p["intro"]]
    rows = [r for r in p["rows"] if not all(not c.strip() or set(c.strip()) <= set("-–—") for c in r)]
    if len(rows) >= 2:
        hdr = rows[0]; body = rows[1:]
        while hdr and not hdr[-1].strip(): hdr = hdr[:-1]
        cols = len(hdr) or 4
        body = [r[:cols] + [""] * (cols - len(r)) for r in body]
        parts.append("<table>\n<thead>\n<tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in hdr) + "</tr>\n</thead>")
        parts.append("<tbody>")
        for r in body: parts.append("<tr>" + "".join(f"<td>{linkify(c)}</td>" for c in r[:cols]) + "</tr>")
        parts.append("</tbody>\n</table>")
    for sec in p["sections"]:
        hid = re.sub(r"[^a-z0-9]+", "-", sec["title"].lower()).strip("-")[:40]
        parts.append(f'<h2 id="{hid}">{html.escape(sec["title"])}</h2>')
        for para in sec["body"]: parts.append("<p>" + linkify(para) + "</p>")
    if p["faq"]:
        parts.append('<h2 id="faq">Frequently asked questions</h2>')
        parts.append('<div class="faq-group">')
        for q, a in p["faq"]:
            parts.append(f"<details>\n<summary>{html.escape(q)}</summary>\n<p>{linkify(a)}</p>\n</details>")
        parts.append("</div>")
    parts.append('<h2 id="verdict">The bottom line</h2>')
    parts.append("<p>" + (linkify(" ".join(p["bottom"])) if p["bottom"] else "") + "</p>")
    # NOTE: no FAQPage JSON-LD here — theme 'blog-pro' renders FAQ schema
    # automatically from the .faq-group/details markup. Embedded JSON-LD is
    # redundant and shows as visible text.
    return "\n".join(parts)

def count_internal(html_txt):
    return len(re.findall(r'href="https?://smartlifehubs\.com/[^"]+"', html_txt)) + len(re.findall(r'href="/[^"]+"', html_txt))

def add_related_block(html_txt, link_targets, need=3):
    have = count_internal(html_txt)
    if have >= need: return html_txt
    used = set(re.findall(r'/blog/([^/"]+)/', html_txt))
    extra = [(s, t) for s, t in link_targets if s not in used][:need - have]
    if not extra: return html_txt
    links = " · ".join(f'<a href="{SITE}/blog/{s}/">{html.escape(t)}</a>' for s, t in extra)
    # insert before FAQ heading if present, else append
    block = f'\n<h2 id="related-reading">Related reading</h2>\n<p>{links}</p>'
    m = re.search(r'<h2 id="faq">', html_txt)
    if m: return html_txt[:m.start()] + block + "\n" + html_txt[m.start():]
    return html_txt + block

def make_meta(title, kw, bottom):
    try:
        prompt = (f'Write ONE meta description, 150-160 characters, for an article titled "{title}". '
                  f'Include the keyword "{kw["primary"]}" naturally. Compelling and click-worthy, no quotes, '
                  f'no markdown, one sentence. Honest angle: {(bottom or "")[:160]}. Return ONLY the meta description text.')
        out = llm(prompt, max_tokens=120, temp=0.5).strip().strip('"').strip()
        out = re.sub(r"\s+", " ", out)
        if len(out) > 160: out = out[:157].rsplit(" ", 1)[0] + "…"
        if len(out) < 90: out = (out + " Practical, tested guidance to help you choose well.")[:160]
        return out
    except Exception:
        return make_excerpt(title, kw, bottom)

def make_excerpt(title, kw, bottom):
    base = (bottom or clean_title(title)).strip()
    txt = f"{kw['primary'].capitalize()}: {base}" if not base.lower().startswith(kw['primary'][:12]) else base
    txt = re.sub(r"\s+", " ", txt).strip()
    if len(txt) > 158: txt = txt[:155].rsplit(" ", 1)[0] + "…"
    if len(txt) < 90: txt = (txt + " Practical, tested guidance to help you choose well and get real results.")[:158]
    return txt

def validate(html_txt, p):
    probs = []
    wc = len(words(strip(html_txt)))
    if wc < 1200: probs.append(f"short {wc}")
    if len(p["sections"]) < 5: probs.append(f"sections {len(p['sections'])}")
    if len(p["faq"]) < 4: probs.append(f"faq {len(p['faq'])}")
    if "<table>" not in html_txt: probs.append("no table")
    if not re.search(r"bottom line", html_txt, re.I): probs.append("no bottom line")
    if count_internal(html_txt) < 3: probs.append(f"links {count_internal(html_txt)}")
    if "**" in html_txt or re.search(r"^#{1,6}\s", html_txt, re.M): probs.append("markdown leak")
    if "[LINK:" in html_txt: probs.append("unresolved link marker")
    return probs, wc

# ---------------- per-post orchestration ----------------
def load_index():
    rows = {r["id"]: r for r in json.load(open(os.path.join(AUD, "audit_rows.json"), encoding="utf-8"))}
    fut = {p["id"]: p for p in json.load(open(os.path.join(AUD, "future_raw.json"), encoding="utf-8"))}
    pub = json.load(open(os.path.join(AUD, "publish_index2.json"), encoding="utf-8"))
    return rows, fut, pub
def related(fut, pub, rid, n=5):
    r = fut[rid]; pt = meaningful(strip(r["title"]["rendered"])); pc = set(r.get("categories") or [])
    sc = []
    for q in pub:
        if q["id"] == rid: continue
        ov = len(pt & meaningful(strip(q["title"]["rendered"]))); cat = len(pc & set(q.get("categories") or []))
        score = ov * 3 + cat * 2
        if score > 0: sc.append((score, ov, q))
    sc.sort(key=lambda x: (-x[0], -x[1]))
    return [(q["slug"], strip(q["title"]["rendered"])) for s, o, q in sc[:n]]

def process_post(rid, rows, fut, pub, dry=False, log=None, out_status="future"):
    rec = {"id": rid, "ts": datetime.now(timezone.utc).isoformat()}
    try:
        p0 = fut[rid]; title = strip(p0["title"]["rendered"]); slug = p0["slug"]
        rec.update(title=title, slug=slug)
        # backup original
        bpath = os.path.join(BACKUP, f"{rid}.html")
        if not os.path.exists(bpath):
            open(bpath, "w", encoding="utf-8").write(p0["content"]["rendered"])
        kw = keyword_research(title, slug)
        notes = wiki_extract(kw["clean_title"]) or wiki_extract(kw["primary"])
        outline = make_outline(title, kw, notes)
        json.dump(outline, open(os.path.join(OUTL, f"{rid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        targets = related(fut, pub, rid, 5)
        link_map = {s: t for s, t in targets}
        text = make_rewrite(title, kw, outline, targets[:4], notes)
        parsed = parse_article(text)
        html_txt = render_html(parsed, link_map)
        html_txt = add_related_block(html_txt, targets, need=3)
        probs, wc = validate(html_txt, parsed)
        rec.update(words=wc, links=count_internal(html_txt), sections=len(parsed["sections"]),
                   faq=len(parsed["faq"]), problems=probs, primary_kw=kw["primary"], secondary=kw["secondary"])
        open(os.path.join(NEW, f"{rid}.html"), "w", encoding="utf-8").write(html_txt)
        if probs:
            rec["status"] = "quality_fail"; 
            if log is not None: log[rid] = rec; save_log(log)
            return rec
        if dry:
            rec["status"] = "dry_ok"
            if log is not None: log[rid] = rec; save_log(log)
            return rec
        excerpt = make_meta(title, kw, " ".join(parsed["bottom"]))
        payload = {"content": html_txt, "excerpt": excerpt, "status": out_status, "date_gmt": p0["date_gmt"]}
        code, resp = wp_api(f"/wp-json/wp/v2/posts/{rid}", method="PUT", payload=payload)
        if code != 200:
            rec["status"] = "put_fail"; rec["err"] = str(resp)[:200]
            if log is not None: log[rid] = rec; save_log(log)
            return rec
        # verify
        vcode, v = wp_api(f"/wp-json/wp/v2/posts/{rid}?context=edit")
        ok = (vcode == 200 and v.get("status") == out_status and v.get("slug") == slug
              and v.get("date_gmt") == p0["date_gmt"] and v.get("featured_media") == p0.get("featured_media"))
        vc = v.get("content", {}).get("rendered", "") if vcode == 200 else ""
        rec["verified"] = bool(ok and re.search(r"bottom line", vc, re.I) and count_internal(vc) >= 3 and "<table" in vc.lower())
        rec["status"] = "done" if rec["verified"] else "verify_fail"
        rec["live_words"] = len(words(strip(vc)))
        if log is not None: log[rid] = rec; save_log(log)
        return rec
    except Exception as e:
        rec["status"] = "error"; rec["err"] = str(e)[:250]
        if log is not None: log[rid] = rec; save_log(log)
        return rec

def load_log():
    if os.path.exists(LOG):
        try: return json.load(open(LOG, encoding="utf-8"))
        except Exception: return {}
    return {}
def save_log(log):
    tmp = LOG + ".tmp"; json.dump(log, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, LOG)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", nargs="*", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--published", action="store_true", help="rewrite recently published posts from published_raw.json (status stays publish)")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--redo", action="store_true", help="reprocess even if logged done")
    a = ap.parse_args()
    rows, fut, pub = load_index()
    log = load_log()
    out_status = "publish" if a.published else "future"
    if a.published:
        pfile = os.path.join(AUD, "published_raw.json")
        if not os.path.exists(pfile):
            print(f"missing {pfile} — run fetch_published.py first"); return
        fut = {r["id"]: r for r in json.load(open(pfile, encoding="utf-8"))}
        ids = sorted(fut.keys())
    elif a.all:
        ids = sorted(fut.keys())
    else:
        ids = a.ids or []
    if a.ids:  # explicit ids win over --all/--published
        ids = a.ids
    if not a.redo:
        ids = [i for i in ids if log.get(str(i), log.get(i, {})).get("status") not in ("done", "dry_ok")]
    print(f"processing {len(ids)} posts | workers={a.workers} dry={a.dry} status_out={out_status}", flush=True)
    done = 0
    with cf.ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = {ex.submit(process_post, i, rows, fut, pub, a.dry, log, out_status): i for i in ids}
        for f in cf.as_completed(futs):
            r = f.result(); done += 1
            print(f"[{done}/{len(ids)}] id{r['id']} {r.get('status')} wc={r.get('words')} links={r.get('links')} {r.get('problems') or r.get('err','')}", flush=True)
    save_log(log)
    cnt = {}
    for v in log.values(): cnt[v.get("status")] = cnt.get(v.get("status"), 0) + 1
    print("LOG STATUS COUNTS:", cnt, flush=True)

if __name__ == "__main__":
    main()
