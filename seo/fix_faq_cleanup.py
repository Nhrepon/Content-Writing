#!/usr/bin/env python3
"""Fix posts that have:
1. Related links at the bottom
2. Multiple FAQ headings (article_factory + theme blocks)
3. Duplicate bottom line headings

Handles both bp-faq (theme) and faq-group (article_factory) structures.
"""
import base64, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

def api(path, method="GET", payload=None, timeout=60, retries=3):
    body = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(SITE + path, data=body, method=method,
                                 headers={"Authorization": AUTH, "User-Agent": "curl/8.9.1"})
    if payload is not None:
        req.add_header("Content-Type", "application/json")
    for i in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < retries - 1:
                time.sleep(6); continue
            return e.code, e.read().decode("utf-8", "replace")[:300]
        except Exception as e:
            if i < retries - 1:
                time.sleep(3); continue
            return 500, str(e)
    return 500, "max retries"

def clean_content(content, pid):
    """Clean a single post's content. Returns (was_modified, new_content)."""
    original = content
    
    # === 1. Remove related links sections ===
    related_patterns = [
        r'<h2[^>]*>[^<]*[Rr]elated[^<]*</h2>.*?(?=<h2|$)',
        r'<h3[^>]*>[^<]*[Rr]elated[^<]*</h3>.*?(?=<h2|<h3|$)',
        r'<p[^>]*>[^<]*[Yy]ou might also[^<]*</p>.*?(?=<h2|<h3|<p|$)',
        r'<p[^>]*>[^<]*[Cc]heck out these[^<]*</p>.*?(?=<h2|<h3|<p|$)',
        r'<div[^>]*class="[^"]*related[^"]*"[^>]*>.*?</div>',
    ]
    for pat in related_patterns:
        content = re.sub(pat, '', content, flags=re.I | re.S)
    
    # === 2. Find the FAQ section start ===
    # Could be bp-faq (theme) or faq-group (article_factory)
    faq_section_start = -1
    faq_section_end = -1
    faq_type = None
    
    # Check for bp-faq (theme block)
    bp_match = re.search(r'<section[^>]*class="[^"]*bp-faq[^"]*"[^>]*>', content)
    if bp_match:
        faq_section_start = bp_match.start()
        bp_end = content.find('</section>', faq_section_start)
        if bp_end >= 0:
            faq_section_end = bp_end + len('</section>')
        faq_type = 'bp-faq'
    else:
        # Check for faq-group (article_factory)
        fg_match = re.search(r'<div class="faq-group">', content)
        if fg_match:
            faq_section_start = fg_match.start()
            fg_end = content.find('</div>', faq_section_start)
            if fg_end >= 0:
                faq_section_end = fg_end + len('</div>')
            faq_type = 'faq-group'
    
    # === 3. Remove duplicate FAQ elements before the FAQ section ===
    if faq_section_start >= 0:
        before_faq = content[:faq_section_start]
        
        # Remove h2#faq
        before_faq = re.sub(r'<h2[^>]*id="faq"[^>]*>.*?</h2>', '', before_faq)
        # Remove h2#frequently-asked-questions
        before_faq = re.sub(r'<h2[^>]*id="frequently-asked-questions"[^>]*>.*?</h2>', '', before_faq)
        # Remove div.faq-group (if we're keeping bp-faq) or remove article_factory faq-group
        if faq_type == 'bp-faq':
            before_faq = re.sub(r'\s*<div class="faq-group">.*?</div>\s*', '', before_faq, flags=re.S)
        # Remove standalone "Frequently Asked Questions" / "Frequently asked questions" H2s
        before_faq = re.sub(r'<h2[^>]*>\s*[Ff]requently [Aa]sked [Qq]uestions\s*</h2>', '', before_faq)
        before_faq = re.sub(r'<h2[^>]*>\s*FAQs?\s*</h2>', '', before_faq)
        
        content = before_faq + content[faq_section_start:]
    
    # === 4. Remove duplicate bottom line headings ===
    bottom_matches = list(re.finditer(r'<h2[^>]*id="(verdict|bottom-line)"[^>]*>.*?</h2>', content))
    if len(bottom_matches) > 1:
        for m in bottom_matches[:-1]:
            content = content[:m.start()] + content[m.end():]
    
    bottom_matches2 = list(re.finditer(r'<h2[^>]*>\s*BOTTOM LINE:\s*</h2>', content, re.I))
    if len(bottom_matches2) > 1:
        for m in bottom_matches2[:-1]:
            content = content[:m.start()] + content[m.end():]
    
    # === 5. Remove empty paragraphs left behind ===
    content = re.sub(r'\s*<p>\s*</p>\s*', '', content)
    content = re.sub(r'\n{3,}', '\n\n', content)
    
    # === 6. Ensure JSON-LD is present exactly once ===
    jsonld_matches = list(re.finditer(r'<script[^>]*application/ld\+json[^>]*>.*?</script>', content, re.S))
    if len(jsonld_matches) > 1:
        for m in jsonld_matches[:-1]:
            content = content[:m.start()] + content[m.end():]
    
    was_modified = (content != original)
    return was_modified, content

def main():
    dry = "--dry-run" in sys.argv
    limit = None
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    
    print(f"{'[DRY RUN] ' if dry else ''}Scanning all posts...")
    
    posts_to_fix = []
    total = 0
    
    for status in ['publish', 'future']:
        page = 1
        while True:
            code, data = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&status={status}&_fields=id,slug,content&context=edit")
            if code != 200:
                print(f"  ERROR fetching {status} page {page}: {code}")
                break
            for p in data:
                total += 1
                content = p.get('content', {}).get('rendered', '')
                modified, new_content = clean_content(content, p['id'])
                if modified:
                    posts_to_fix.append({
                        'id': p['id'],
                        'slug': p['slug'],
                        'status': status,
                        'old_len': len(content),
                        'new_len': len(new_content),
                        'new_content': new_content,
                    })
            if len(data) < 100:
                break
            page += 1
    
    print(f"  Total posts: {total}")
    print(f"  Posts needing fix: {len(posts_to_fix)}")
    
    if limit:
        posts_to_fix = posts_to_fix[:limit]
        print(f"  Limited to: {len(posts_to_fix)}")
    
    if not posts_to_fix:
        print("Nothing to fix!")
        return
    
    print(f"\nSamples:")
    for p in posts_to_fix[:10]:
        print(f"  id={p['id']:>4} [{p['status']:<7}] {p['slug'][:50]:<50} {p['old_len']} -> {p['new_len']} chars")
    
    if dry:
        print(f"\n[DRY RUN] Would update {len(posts_to_fix)} posts")
        return
    
    ok = err = 0
    for p in posts_to_fix:
        code, resp = api(f"/wp-json/wp/v2/posts/{p['id']}", method="PUT", payload={"content": p['new_content']})
        if code == 200:
            ok += 1
        else:
            err += 1
            print(f"  ERR id={p['id']}: {code} {str(resp)[:80]}")
        time.sleep(0.08)
    
    print(f"\nDONE ok={ok} err={err}")

if __name__ == "__main__":
    main()
