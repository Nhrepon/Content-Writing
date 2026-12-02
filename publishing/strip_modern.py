#!/usr/bin/env python3
"""Deterministic markup cleaner for old Gutenberg-style WP content.
Strips wp-block-* classes, unwraps table figures, removes embedded body images,
and normalizes whitespace — WITHOUT touching the theme bp-faq block or prose.

Usage: python strip_modern.py <in.html> <out.html>
"""
import re, sys

# class attribute that may be preceded by space and followed by '>' or space
# preserve the theme's own block class (and core semantic classes)
_KEEP = {"wp-block-blog-pro-faq"}
def strip_block_classes(html):
    # remove wp-block-* class tokens from any class attribute
    html = re.sub(r'\sclass="([^"]*)"',
                  lambda m: ' class="' + ' '.join(
                      t for t in m.group(1).split()
                      if (not t.startswith('wp-block-') and not t.startswith('has-')) or t in _KEEP
                  ).strip() + '"' if m.group(1).strip() else '',
                  html)
    # drop now-empty class attributes
    html = re.sub(r'\sclass=""', '', html)
    return html

def unwrap_tables(html):
    # <figure class="wp-block-table">...<table>...</table></figure> -> keep <table>
    def repl(m):
        return m.group(1)
    html = re.sub(r'<figure[^>]*class="[^"]*wp-block-table[^"]*"[^>]*>(.*?</table>)\s*</figure>', repl, html, flags=re.S)
    # also <figure class="wp-block-table"><table ...> ... </table></figure> handled above
    return html

def strip_images(html):
    # remove <figure class="wp-block-image">...</figure> and <div class="wp-block-image">...</div>
    html = re.sub(r'<figure[^>]*class="[^"]*wp-block-image[^"]*"[^>]*>.*?</figure>', '', html, flags=re.S)
    html = re.sub(r'<div[^>]*class="[^"]*wp-block-image[^"]*"[^>]*>.*?</div>', '', html, flags=re.S)
    html = re.sub(r'<img[^>]*>', '', html)  # any stray <img>
    return html

def tidy(html):
    # strip <p class="..."></p> empties, and remove leftover empty p
    html = re.sub(r'<p[^>]*></p>', '', html)
    html = re.sub(r'<p[^>]*>\s*</p>', '', html)
    # remove <br /> duplicates and empty lines
    html = re.sub(r'\n{3,}', '\n\n', html)
    # drop wp-block-list-item styling is not a class; keep <ul>/<li>
    html = html.strip()
    return html

def clean(html):
    html = strip_images(html)
    html = strip_block_classes(html)
    html = unwrap_tables(html)
    html = tidy(html)
    return html

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    text = open(src, encoding="utf-8").read()
    out = clean(text)
    open(dst, "w", encoding="utf-8").write(out)
    # report
    import json
    report = {
        "in_len": len(text), "out_len": len(out),
        "wpblock_before": text.count("wp-block-paragraph"),
        "wpblock_after": out.count("wp-block-paragraph"),
        "images_removed": len(re.findall(r'wp-block-image|<img', text)),
        "has_faq_block": "bp-faq wp-block-blog-pro-faq" in out,
    }
    print(json.dumps(report))
