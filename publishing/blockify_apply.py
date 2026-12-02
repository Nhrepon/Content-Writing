#!/usr/bin/env python3
"""Apply the blockify plan: PUT Gutenberg block content for every convertible plain-HTML post.

Reads blockify_plan.json + blockify_raw.json produced by blockify_dryrun.py.
Usage: blockify_apply.py [--limit N] [--ids N N ...] [--dry]
"""
import base64, importlib.util, json, os, re, sys, urllib.request

HERE = r"C:\Users\NHRepon\Desktop\content\publishing"
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
_un = CFG["username"]
_pw = CFG["app_password"]
AUTH = "Basic " + base64.b64encode((_un + ":" + _pw).encode()).decode()
UA = {"User-Agent": "curl/8.9.1"}
PLAN = os.path.join(HERE, "blockify_plan.json")
CACHE = os.path.join(HERE, "blockify_raw.json")

spec = importlib.util.spec_from_file_location("h2b", os.path.join(HERE, "html_to_blocks.py"))
h2b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h2b)

DRY = "--dry" in sys.argv


def norm(s):
    """Undo WP's re-serialisation of the FAQ block JSON and its < > " escaping."""
    s = re.sub(r"\\u003c", "<", s)
    s = re.sub(r"\\u003e", ">", s)
    s = re.sub(r"\\u0022", '"', s)
    s = re.sub(r"\\u0026", "&", s)
    s = re.sub(r"\\u00d7", "x", s)

    def fix(m):
        return re.sub(r"\s*([:,])\s*", r"\1", m.group(0))
    return re.sub(r'\{"items".*\}', fix, s, flags=re.S)
LIMIT = None
if "--limit" in sys.argv:
    LIMIT = int(sys.argv[sys.argv.index("--limit") + 1])
ONLY = None
if "--ids" in sys.argv:
    i = sys.argv.index("--ids")
    ONLY = {int(x) for x in sys.argv[i + 1:] if x.isdigit()}


def api(path, method="GET", payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(SITE + path, data=data, method=method)
    r.add_header("Authorization", AUTH)
    r.add_header("Content-Type", "application/json")
    r.add_header("User-Agent", UA["User-Agent"])
    with urllib.request.urlopen(r, timeout=120) as x:
        return json.loads(x.read().decode())


plan = json.load(open(PLAN, encoding="utf-8"))
raw_map = json.load(open(CACHE, encoding="utf-8"))
targets = [r for r in plan if r.get("convertible")]
if ONLY:
    targets = [r for r in targets if r["id"] in ONLY]
if LIMIT:
    targets = targets[:LIMIT]
print(f"targets: {len(targets)} | dry={DRY}")

done, failed = [], []
for n, r in enumerate(targets, 1):
    pid, slug = r["id"], r["slug"]
    raw = raw_map[str(pid)]
    try:
        conv = h2b.convert(raw)
    except SystemExit as e:
        failed.append((pid, slug, f"convert: {e}"))
        print(f"[{n}/{len(targets)}] {pid} {slug} CONVERT FAIL {e}")
        continue
    if DRY:
        print(f"[{n}/{len(targets)}] {pid} {slug} would put ({len(raw)} -> {len(conv)})")
        continue
    try:
        res = api(f"/wp-json/wp/v2/posts/{pid}", method="PUT", payload={"content": conv})
        back = api(f"/wp-json/wp/v2/posts/{pid}?context=edit&_fields=content")["content"]["raw"].strip()
        ok = norm(back) == norm(conv)
        if not ok:
            failed.append((pid, slug, f"stored content differs (sent {len(conv)}, got {len(back)})"))
        done.append((pid, slug, res["status"], ok))
        print(f"[{n}/{len(targets)}] {pid} {slug} PUT status={res['status']} stored_matches={ok}")
    except Exception as e:
        failed.append((pid, slug, str(e)))
        print(f"[{n}/{len(targets)}] {pid} {slug} PUT FAIL {e}")

print()
print(f"done {len(done)} | failed {len(failed)}")
for pid, slug, why in failed:
    print("   FAIL", pid, slug, why)
