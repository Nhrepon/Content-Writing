#!/usr/bin/env python3
"""Post category-1 fitness articles: render thumb -> upload media -> create draft
post (content, slug, cats, tags, excerpt) -> set featured_media -> mark idea.md.

Usage:
  python post_pipeline.py <spec_id>         # post one spec (e.g. 1 or 20)
  python post_pipeline.py all               # post all specs except skipped
  python post_pipeline.py --dry-run         # print plan only

Requires: posts/specs.json, posts/articles/<spec_id>.html (article body HTML),
make_thumb.py, wp_config.json
"""
import argparse, base64, json, os, re, subprocess, sys, time, urllib.request, urllib.error, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
SPECS = json.load(open(os.path.join(HERE, "posts", "specs.json"), encoding="utf-8"))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
SKIP_IDS = {12}  # jump rope already published as post 111

CATS = {"Fitness": 5, "Exercise": 13, "Gadgets": 9}
_tag_cache = {}

def resolve_tags(names):
    """Map tag names -> WP tag IDs (create missing ones)."""
    ids = []
    for name in (names or []):
        name = str(name).strip()
        if not name:
            continue
        if name in _tag_cache:
            ids.append(_tag_cache[name])
            continue
        found = api(f"/wp-json/wp/v2/tags?search={urllib.parse.quote(name)}&per_page=5")
        tid = None
        for t in found:
            if t.get("name", "").lower() == name.lower():
                tid = t["id"]
                break
        if tid is None:
            # Create the tag, but recover from the term_exists race (search missed it
            # but it already exists) by pulling term_id out of the 400 response.
            try:
                t = api("/wp-json/wp/v2/tags", method="POST", payload={"name": name})
                tid = t["id"]
            except SystemExit as e:
                m = re.search(r'"term_id":(\d+)', str(e))
                if m:
                    tid = int(m.group(1))
                else:
                    raise
        _tag_cache[name] = tid
        ids.append(tid)
    return ids

def slugify(t):
    t = t.lower().strip()
    t = re.sub(r"[^a-z0-9\s-]", "", t)
    return re.sub(r"[\s-]+", "-", t).strip("-")


def evergreen(t):
    """Strip the year (and a dangling 'of/in/for') so URLs stay evergreen."""
    t = re.sub(r"\b(?:of|in|for)?\s*\b(?:19|20)\d{2}\b", " ", t, flags=re.I)
    return slugify(t)

def api(path, method="GET", payload=None, timeout=60, retries=3):
    req = urllib.request.Request(SITE + path, method=method)
    req.add_header("Authorization", AUTH)
    if payload is not None:
        req.add_header("Content-Type", "application/json")
        req.data = json.dumps(payload).encode("utf-8")
    for i in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if e.code == 429 and i < retries - 1:
                time.sleep(5); continue
            sys.exit(f"HTTP {e.code} {method} {path}: {body[:400]}")
        except Exception as e:
            if i < retries - 1:
                time.sleep(3); continue
            sys.exit(f"ERROR {method} {path}: {e}")

def render_thumb(spec):
    spec_id = spec["id"]
    thumb_spec = spec.get("thumb")
    if not thumb_spec:
        return None
    slug = evergreen(spec.get("slug") or spec["title"])
    sfile = os.path.join(HERE, "posts", f"thumb_{spec_id}.json")
    thumb_spec = dict(thumb_spec, id=spec_id)  # drives per-post background palette
    png = os.path.join(HERE, "posts", f"{slug}.png")
    with open(sfile, "w", encoding="utf-8") as f:
        json.dump(thumb_spec, f, ensure_ascii=False)
    subprocess.run([sys.executable, os.path.join(HERE, "make_thumb.py"), sfile, png],
                   check=True, capture_output=True, timeout=180)
    os.remove(sfile)
    return png

def upload_media(png, alt_text):
    with open(png, "rb") as f:
        data = f.read()
    fname = os.path.basename(png)
    for attempt in range(4):
        try:
            req = urllib.request.Request(SITE + "/wp-json/wp/v2/media" + f"?alt_text={urllib.parse.quote(alt_text)}", data=data, method="POST")
            req.add_header("Authorization", AUTH)
            req.add_header("Content-Disposition", f'attachment; filename="{fname}"')
            req.add_header("Content-Type", "image/png")
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read().decode("utf-8"))["id"]
        except Exception as e:
            print(f"    media upload attempt {attempt+1} failed: {e}", flush=True)
            time.sleep(4)
    sys.exit(f"FAILED media upload for {png} after 4 attempts")

def read_article(spec_id):
    p = os.path.join(HERE, "posts", "articles", f"{spec_id}.html")
    if not os.path.exists(p):
        raise FileNotFoundError(p)
    with open(p, encoding="utf-8") as f:
        return f.read().strip()

def mark_idea_done(spec):
    spec_id = spec["id"]
    title = spec["title"]
    path = os.path.abspath(os.path.join(HERE, "..", "idea.md"))
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()
    changed = False
    # token prefix: first 4 significant words of the spec title
    sig = [w for w in title.lower().split() if w not in {"of", "the", "and", "for", "in"}][:4]
    for i, ln in enumerate(lines):
        m = re.match(r"^(\d+)\.\s+(\[[HML]\])?\s*(.*)$", ln)
        if not m or int(m.group(1)) != spec_id:
            continue
        line_title = m.group(3).strip()
        # skip section headers like "1. FITNESS & WORKOUT EQUIPMENT (30)"
        upper_ratio = sum(1 for c in line_title if c.isalpha() and c.isupper()) / max(1, sum(1 for c in line_title if c.isalpha()))
        if upper_ratio > 0.6:
            continue
        ltokens = line_title.lower().split()
        if all(any(t in lt for lt in ltokens) for t in sig):
            if "<-- POSTED" not in ln:
                lines[i] = ln.rstrip("\n") + " <-- POSTED as draft" + "\n"
                changed = True
            break
    if changed:
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(lines)
    return changed

def slug_exists(slug):
    try:
        posts = api(f"/wp-json/wp/v2/posts?slug={slug}&status=draft,publish,pending")
        return bool(posts)
    except SystemExit:
        return False

def post_one(spec, stage="publish", dry=False, status="publish"):
    spec_id = spec["id"]
    print(f"=== [{spec_id}] {spec['title'][:70]}", flush=True)
    if spec_id in SKIP_IDS:
        print("  SKIP (already published as post 111)", flush=True)
        return "skip"
    slug = evergreen(spec.get("slug") or spec["title"])
    if stage == "publish" and slug_exists(slug):
        mark_idea_done(spec)
        print(f"  SKIP (draft with slug '{slug}' already exists)", flush=True)
        return "exists"
    try:
        article = read_article(spec_id)
    except FileNotFoundError:
        if stage == "generate":
            # Robust: auto-generate the missing article (with validation + retry),
            # then fall through to thumbnail render in the same pass.
            print(f"  generating missing article {spec_id}...", flush=True)
            try:
                subprocess.run(
                    [sys.executable, os.path.join(HERE, "article_factory.py"), str(spec_id)],
                    check=True, capture_output=True, timeout=900)
                article = read_article(spec_id)
            except Exception as e:
                print(f"  ARTICLE FAILED: {e}", flush=True)
                return "article-error"
        else:
            print(f"  MISSING article posts/articles/{spec_id}.html", flush=True)
            return "missing"
    if stage == "generate":
        # Phase 1: render thumbnail locally, NO WordPress calls.
        try:
            png = render_thumb(spec)
        except Exception as e:
            print(f"  THUMB FAILED: {e}", flush=True)
            return "thumb-error"
        print(f"  GENERATED thumb -> {os.path.basename(png)}", flush=True)
        return "generated"
    if len(article) < 3000:
        print(f"  WARN article file suspiciously short ({len(article)} chars)", flush=True)
    # Phase 2 (publish): reuse the locally-rendered PNG if present, else render once.
    png = os.path.join(HERE, "posts", f"{slug}.png")
    if not os.path.exists(png):
        try:
            png = render_thumb(spec)
        except Exception as e:
            print(f"  THUMB FAILED: {e}", flush=True)
            return "thumb-error"
    if dry:
        print(f"  [dry] would post: slug={slug} cats={spec['cats']} thumb={'Y' if png else 'N'}", flush=True)
        return "dry"
    try:
        media_id = upload_media(png, spec["title"]) if png else None
    except SystemExit:
        return "media-error"
    try:
        tag_ids = resolve_tags(spec.get("tags", []))
    except SystemExit as e:
        print(f"  TAG RESOLVE FAILED: {e}", flush=True)
        tag_ids = []
    payload = {
        "title": spec["title"],
        "content": article,
        "status": status,
        "slug": slug,
        "categories": spec.get("cats", [CATS["Fitness"]]),
        "tags": tag_ids,
        "excerpt": spec.get("meta", spec["title"]),
        "author": spec.get("author", 9),
    }
    if media_id:
        payload["featured_media"] = media_id
    try:
        post = api("/wp-json/wp/v2/posts", method="POST", payload=payload)
    except SystemExit as e:
        print(f"  POST FAILED: {e}", flush=True)
        return "post-error"
    # Robustness guard: the site may auto-publish some posts; enforce the requested status.
    if post.get("status", "publish") != status:
        try:
            api(f"/wp-json/wp/v2/posts/{post['id']}", method="PUT", payload={"status": status})
            post["status"] = status
            print(f"  (auto-reverted to {status})", flush=True)
        except SystemExit as e:
            print(f"  WARN could not force {status}: {e}", flush=True)
    pid = post["id"]
    mark_idea_done(spec)
    print(f"  OK id={pid} thumb={media_id} link={post['link']}", flush=True)
    return "ok"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", nargs="?", default="all",
                    help="spec id(s, comma separated), 'all', or 'all --dry-run' (default: all)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stage", choices=["generate", "publish"], default="publish")
    ap.add_argument("--status", choices=["draft", "publish", "future"], default="publish",
                    help="post status (default publish)")
    ap.add_argument("--min", type=int, default=None)
    ap.add_argument("--max", type=int, default=None)
    args = ap.parse_args()
    if args.target == "all":
        ids = [s["id"] for s in SPECS]
    else:
        ids = [int(x) for x in args.target.split(",")]
    if args.min is not None or args.max is not None:
        ids = [i for i in ids if (args.min is None or i >= args.min) and (args.max is None or i <= args.max)]
    for s in SPECS:
        if s["id"] in ids:
            post_one(s, stage=args.stage, dry=args.dry_run, status=args.status)
            time.sleep(0.5)

if __name__ == "__main__":
    main()
