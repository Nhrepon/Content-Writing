#!/usr/bin/env python3
"""AdSense audit: fetch every public page (GET), scan for AdSense-problem content."""
import json, base64, urllib.request, urllib.parse, re, os, time

CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wp_config.json")))
SITE = "https://smartlifehubs.nhrepon.com/"
AUTH = base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

def get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")
    except Exception as e:
        return None, str(e)

def api(path):
    url = SITE.rstrip("/") + "/wp-json/wp/v2/" + path.lstrip("/")
    req = urllib.request.Request(url, headers={"Authorization": "Basic " + AUTH, "User-Agent": "curl/8.9.1"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return {"__err__": e.code, "__body__": e.read().decode()[:300]}
    except Exception as e:
        return {"__err__": str(e)}

# 1) List all pages via REST (authoritative for content)
print("=" * 70)
print("1) ALL PAGES (REST, context=edit)")
print("=" * 70)
pages = api("pages?per_page=100&status=publish,draft,pending&context=edit")
page_ids = []
for p in pages:
    page_ids.append(p["id"])
    print(f"  id={p['id']:>4} status={p['status']:<8} slug={p.get('slug','')!r:<28} title={p.get('title',{}).get('rendered','')!r}")

# 2) Fetch rendered public HTML for each page
print("\n" + "=" * 70)
print("2) PUBLIC RENDER (GET each slug)")
print("=" * 70)
rendered = {}
for p in pages:
    slug = p.get("slug", "")
    url = SITE.rstrip("/") + "/" + slug + "/"
    st, html = get(url)
    rendered[slug] = (st, html)
    print(f"  /{slug}/  http={st}  bytes={len(html)}")

# 3) Scan rendered HTML for AdSense-problem signals
print("\n" + "=" * 70)
print("3) ADSENSE PROBLEM SCAN")
print("=" * 70)

PROBLEM_PATTERNS = {
    "adult / sexual": r"\b(nude|naked|porn|xxx|adult|escort|hooker|milf|boob|penis|vagina|orgasm|sex|sexual|erotic)\b",
    "violence / weapons": r"\b(kill|murder|suicide|bomb|gun|weapon|attack|torture|behead|mass shooting)\b",
    "hate / discrimination": r"\b(hate|racist|bigot|slur|white suprem|nazi|antisemit)\b",
    "drugs / alcohol": r"\b(cocaine|heroin|meth|fentanyl|marijuana|cannabis|weed|vape|e-cigarette|alcohol|beer|wine|whiskey)\b",
    "gambling / betting": r"\b(betting|casino|slot machine|poker|lottery|gambling|sportsbook|bookmaker)\b",
    "pharma / prescription": r"\b(prescription|pharma|pill|medication|drug|treatment|cure)\b",
    "fake news / misleading": r"\b(fake news|misleading|scam|fraud|pyramid|ponzi|get rich quick|work from home)\b",
    "adware / spyware": r"\b(adware|spyware|malware|ransomware|phishing)\b",
    "ad placement red flags": r"\b(adsense|google ads)\b",
}

for slug, (st, html) in rendered.items():
    if st != 200 or not html:
        print(f"  [SKIP] /{slug}/ http={st} (not rendered)")
        continue
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()
    hits = []
    for label, pat in PROBLEM_PATTERNS.items():
        found = re.findall(pat, text, flags=re.IGNORECASE)
        if found:
            hits.append(f"{label}: {len(found)}x ({', '.join(sorted(set(found))[:6])})")
    if hits:
        print(f"\n  !! /{slug}/ ({len(text.split())} words)")
        for h in hits:
            print(f"      - {h}")
    else:
        print(f"  OK /{slug}/ ({len(text.split())} words) — no problem signals")

# 4) Schema / structured data check (AdSense cares about legit content + schema)
print("\n" + "=" * 70)
print("4) SCHEMA / STRUCTURED DATA IN RENDERED HTML")
print("=" * 70)
for slug, (st, html) in rendered.items():
    if st != 200 or not html:
        continue
    types = re.findall(r'"@type"\s*:\s*"([A-Za-z]+)"', html)
    if types:
        print(f"  /{slug}/ -> {sorted(set(types))}")
    else:
        print(f"  /{slug}/ -> (none)")

# 5) Adsense-specific: check for ad placeholders / ad units already present
print("\n" + "=" * 70)
print("5) AD PLACEMENT / ADSENSE CODE PRESENT?")
print("=" * 70)
for slug, (st, html) in rendered.items():
    if st != 200 or not html:
        continue
    flags = []
    if "adsense" in html.lower():
        flags.append("AdSense code present")
    if "google_ads" in html.lower():
        flags.append("google_ads code present")
    if "adsbygoogle" in html.lower():
        flags.append("adsbygoogle present")
    if "adsense" not in html.lower() and "google_ads" not in html.lower() and "adsbygoogle" not in html.lower():
        flags.append("NO ad code detected")
    print(f"  /{slug}/ -> {', '.join(flags)}")