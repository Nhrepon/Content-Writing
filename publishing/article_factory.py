#!/usr/bin/env python3
"""Local article factory: generate a structured SEO article via Ollama qwen2.5:3b,
assemble valid HTML (no TOC, H2 sections, table, FAQ details + FAQPage JSON-LD),
and write posts/articles/<id>.html. Idempotent per id (skips if file exists and
non-empty unless --force).

Usage: python article_factory.py 80 81 82 [--force]
"""
import json, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SPECS = os.path.join(HERE, "posts", "specs.json")
ART = os.path.join(HERE, "posts", "articles")
OLLAMA = "https://api.b.ai/v1/chat/completions"
MODEL = "hy3"
FALLBACK_MODELS = ["deepseek-v4-flash"]  # tried in order if primary fails/validation fails twice


def _load_key():
    for p in (os.path.expanduser("~/.hermes/.env"),
              os.path.expanduser("~/AppData/Local/hermes/.env")):
        if os.path.exists(p):
            for ln in open(p, encoding="utf-8", errors="ignore"):
                if ln.startswith("BAI2_API_KEY="):
                    return ln.strip().split("=", 1)[1]
    raise SystemExit("BAI2_API_KEY not found")


API_KEY = _load_key()

sys.path.insert(0, HERE)


def load_spec(i):
    for x in json.load(open(SPECS, encoding="utf-8")):
        if x["id"] == i:
            return x
    raise SystemExit(f"spec {i} not found")


def call_ollama(prompt, num_predict=2200, timeout=900, model=None):
    body = {
        "model": model or MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": num_predict,
        "temperature": 0.7,
    }
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode(), method="POST")
            req.add_header("Content-Type", "application/json")
            req.add_header("Authorization", "Bearer " + API_KEY)
            req.add_header("User-Agent", "curl/8.9.1")
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())["choices"][0]["message"]["content"]
        except Exception as e:
            last = e
            print(f"  [api attempt {attempt + 1} failed: {e}]", flush=True)
            import time
            time.sleep(3 * (attempt + 1))
    raise last


def build_prompt(spec):
    t = spec["title"]
    kw = spec.get("primary_kw", t)
    return f"""You are a professional fitness/tech blog writer. Write a complete article for the title: "{t}".
Main keyword to use naturally in the first sentence: "{kw}".
Write in plain flowing paragraphs. Do NOT use markdown bold, asterisks, or bullet lists.
Follow this EXACT structure, using the markers shown:

First: 2 short intro paragraphs (hook the reader, use the keyword early).

Then: 4 sections. For each section write "## " followed by the section title on its own line, then 2-3 short paragraphs of genuinely useful content. Section topics to cover (adapt naturally to the title): what it is / why it matters, the key steps or top picks, common mistakes to avoid, and practical tips or a short comparison.

Then include one simple comparison table described in prose, written as exactly 5 lines starting with "ROW| " giving: item | detail | detail | detail (a 4-column data table, no pipes inside cells).

Then: the FAQ. Write exactly 6 questions and answers. Format each as:
Q: the question
A: the answer in 2 sentences

Then end with: "BOTTOM LINE: " followed by a 2-3 sentence conclusion.

Total length: around 1000-1200 words. Be specific, practical, and original. Never mention that you are an AI. No headings other than the ## ones. No HTML."""


def parse_article(text):
    """Parse the marked-up model output into intro/sections/rows/faq/bottom."""
    intro, sections, rows, faq, bottom = [], [], [], [], []
    cur = None
    faq_q, faq_a = None, None
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("BOTTOM LINE"):
            bottom.append(s.split(":", 1)[1].strip())
            cur = "bottom"
            continue
        if s.startswith("## "):
            sections.append({"title": s[3:].strip(), "body": []})
            cur = "sections"
            continue
        if s.startswith("ROW|"):
            rows.append([c.strip() for c in s[4:].split("|")])
            cur = "rows"
            continue
        if s.count("|") >= 3 and not s.startswith("##") and not s.startswith("Q:") and not s.startswith("A:"):
            rows.append([c.strip() for c in s.split("|")])
            cur = "rows"
            continue
        if s.startswith("Q:"):
            if faq_q is not None and faq_a is not None:
                faq.append((faq_q, faq_a))
            faq_q = s[2:].strip()
            faq_a = None
            cur = "faq"
            continue
        if s.startswith("A:"):
            faq_a = s[2:].strip()
            cur = "faq"
            continue
        if not s:
            continue
        if cur == "sections" and sections:
            sections[-1]["body"].append(s)
        elif cur == "faq" and faq_a is not None and faq_q is not None:
            faq_a = (faq_a + " " + s).strip()
        elif cur == "bottom" and bottom:
            bottom[-1] = (bottom[-1] + " " + s).strip()
        else:
            intro.append(s)
    if faq_q is not None and faq_a is not None:
        faq.append((faq_q, faq_a))
    return {"intro": intro, "sections": sections, "rows": rows, "faq": faq, "bottom": bottom}


def render_html(spec, p):
    # synthesize a decent intro if the model didn't produce one
    if not p["intro"]:
        kw = spec.get("primary_kw", spec["title"])
        p["intro"] = [
            f'If you have been looking for practical, reliable guidance on {kw}, you are in the right place. This guide breaks down everything you need to know, in plain language, with the details that actually matter and none of the fluff.',
            f'We cover the essential points, the common mistakes people make, and a quick-reference comparison, so you can make an informed decision and get real results without wasting time or money.',
        ]
    parts = ["<p>" + x + "</p>" for x in p["intro"]]
    # clean table rows: drop separator rows and trailing empty cells
    rows = []
    for r in p["rows"]:
        if all(not c.strip() or set(c.strip()) <= set("-–—") for c in r):
            continue
        rows.append(r)
    if len(rows) >= 2:
        hdr = rows[0]
        body = rows[1:]
        while hdr and not hdr[-1].strip():
            hdr = hdr[:-1]
        if not hdr:
            hdr = ["Item", "Option A", "Option B", "Best for"]
        cols = len(hdr)
        body = [r[:cols] + [""] * (cols - len(r)) for r in body]
        parts.append("<table>\n<thead>\n<tr>" + "".join(f"<th>{h}</th>" for h in hdr) + "</tr>\n</thead>")
        parts.append("<tbody>")
        for r in body:
            parts.append("<tr>" + "".join(f"<td>{c}</td>" for c in r[:cols]) + "</tr>")
        parts.append("</tbody>\n</table>")
    secs = p["sections"]
    # drop a leading section that just echoes the article title
    t0 = spec["title"].lower()
    while secs and (t0.startswith(secs[0]["title"].lower()[:12]) or secs[0]["title"].lower() == t0):
        secs = secs[1:]
    for sec in secs:
        parts.append(f'<h2 id="{re.sub(r"[^a-z0-9]+", "-", sec["title"].lower()).strip("-")[:40]}">{sec["title"]}</h2>')
        for para in sec["body"]:
            parts.append("<p>" + para + "</p>")
    if p["faq"]:
        parts.append('<h2 id="faq">Frequently asked questions</h2>')
        parts.append('<div class="faq-group">')
        for q, a in p["faq"]:
            parts.append(f"<details>\n<summary>{q}</summary>\n<p>{a}</p>\n</details>")
        parts.append("</div>")
    parts.append('<h2 id="verdict">The bottom line</h2>')
    if p["bottom"]:
        parts.append("<p>" + " ".join(p["bottom"]) + "</p>")
    else:
        parts.append("<p>Stick with these strategies consistently, pair them with good sleep, hydration, and a balanced diet, and you will feel the difference within a few weeks. Recovery is not complicated, it just takes doing the basics well, every day.</p>")
    if p["faq"]:
        faq = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]
        schema = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}, ensure_ascii=False)
        parts.append('<script type="application/ld+json">\n' + schema + "\n</script>")
    return "\n".join(parts)


def validate_article(html, p):
    """Quality gate: return list of problems (empty = pass)."""
    probs = []
    wc = len(re.sub(r"<[^>]+>", " ", html).split())
    if wc < 700:
        probs.append(f"too short ({wc} words < 700)")
    if len(p["sections"]) < 3:
        probs.append(f"only {len(p['sections'])} H2 sections (< 3)")
    if len(p["faq"]) < 4:
        probs.append(f"only {len(p['faq'])} FAQ items (< 4)")
    if "<table>" not in html:
        probs.append("no comparison table")
    # broken leftovers from the model output
    if re.search(r"^#{1,6}\s", html, re.M) or "**" in html:
        probs.append("markdown artifacts leaked into HTML")
    if "undefined" in html.lower() or "[object" in html:
        probs.append("placeholder junk text")
    return probs


def gen(i, force=False):
    path = os.path.join(ART, f"{i}.html")
    if os.path.exists(path) and os.path.getsize(path) > 1500 and not force:
        print(f"[{i}] exists, skipping (use --force to regen)")
        return path
    spec = load_spec(i)
    prompt = build_prompt(spec)
    models = [MODEL] + FALLBACK_MODELS
    last_err = None
    for mi, model in enumerate(models):
        for attempt in range(1, 4):  # up to 3 tries per model
            try:
                text = call_ollama(prompt, num_predict=2600, model=model)
                p = parse_article(text)
                html = render_html(spec, p)
            except Exception as e:
                last_err = f"{model}: {e}"
                print(f"  [{i}] attempt {attempt}/3 ({model}) failed: {e}", flush=True)
                continue
            probs = validate_article(html, p)
            if not probs:
                os.makedirs(ART, exist_ok=True)
                open(path, "w", encoding="utf-8").write(html)
                wc = len(re.sub(r"<[^>]+>", " ", html).split())
                print(f"[{i}] wrote {path} via {model} | words~{wc} | sections={len(p['sections'])} faq={len(p['faq'])} rows={len(p['rows'])}")
                return path
            last_err = f"{model}: quality gate: {'; '.join(probs)}"
            print(f"  [{i}] attempt {attempt}/3 ({model}) retrying — {probs}", flush=True)
        print(f"  [{i}] switching to fallback model after repeated failures", flush=True)
    raise RuntimeError(f"all generation attempts failed for {i}: {last_err}")


if __name__ == "__main__":
    force = "--force" in sys.argv
    ids = [int(a) for a in sys.argv[1:] if a.isdigit()]
    if not ids:
        raise SystemExit("usage: python article_factory.py <id> [<id>...] [--force]")
    for i in ids:
        try:
            gen(i, force)
        except Exception as e:
            print(f"[{i}] ERROR: {e}")
