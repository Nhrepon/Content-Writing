#!/usr/bin/env python3
"""Generate + upload featured thumbnails for posts missing one, then attach.
Style (user pref v3): solid green highlight bg, big white bold title, high contrast.
"""
import base64, html, json, os, re, textwrap, time, urllib.request, urllib.parse
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
FONT = r"C:\Windows\Fonts\segoeuib.ttf"
FONTB = r"C:\Windows\Fonts\segoeuib.ttf"

def font(size):
    try: return ImageFont.truetype(FONT, size)
    except Exception: return ImageFont.load_default()

def wrap_text(text, font, maxw, maxh=None):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.getbbox(test)[2] <= maxw:
            cur = test
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines

def make_thumb(title, path):
    W, H = 1200, 675
    img = Image.new("RGB", (W, H), (16, 163, 74))
    dr = ImageDraw.Draw(img)
    # subtle gradient
    for y in range(H):
        t = y / H
        r = int(16 * t + 5 * (1 - t)); g = int(163 * t + 150 * (1 - t)); b = int(74 * t + 60 * (1 - t))
        dr.line([(0, y), (W, y)], fill=(r, g, b))
    # dark left accent bar
    dr.rectangle([0, 0, 26, H], fill=(5, 100, 45))
    # title, wrapped, white bold
    f = font(64)
    lines = wrap_text(title, f, W - 150)
    # cap lines
    lines = lines[:5]
    # vertical start
    line_h = 92
    total = line_h * len(lines)
    y0 = (H - total) // 2
    y = y0
    for ln in lines:
        dr.text((100, y), ln, font=f, fill=(255, 255, 255))
        y += line_h
    img.save(path)
    return path

def upload(pid, title, png):
    with open(png, "rb") as fh:
        data = fh.read()
    r = urllib.request.Request(SITE + "/wp-json/wp/v2/media?alt_text=" + urllib.parse.quote(title),
                               data=data, method="POST")
    r.add_header("Authorization", AUTH)
    r.add_header("Content-Disposition", 'attachment; filename="%s.png"' % os.path.splitext(os.path.basename(png))[0])
    r.add_header("Content-Type", "image/png")
    r.add_header("User-Agent", "curl/8.9.1")
    with urllib.request.urlopen(r, timeout=120) as x:
        media = json.loads(x.read().decode())
    media_id = media["id"]
    # attach to post
    body = json.dumps({"featured_media": media_id}).encode()
    rq = urllib.request.Request(SITE + f"/wp-json/wp/v2/posts/{pid}", data=body, method="PUT")
    rq.add_header("Authorization", AUTH); rq.add_header("Content-Type", "application/json"); rq.add_header("User-Agent", "curl/8.9.1")
    with urllib.request.urlopen(rq, timeout=60) as x:
        post = json.loads(x.read().decode())
    return media_id, post.get("featured_media")

os.makedirs("thumbnails", exist_ok=True)
todo = json.load(open(os.path.join(HERE, "featured_todo.json")))
for item in todo:
    title = html.unescape(item["title"]).replace("&#038;", "&")
    slug = item["slug"]
    png = os.path.join(HERE, "thumbnails", slug + ".png")
    make_thumb(title, png)
    try:
        media_id, fm = upload(item["id"], title, png)
        print("OK %s | media=%s featured_media=%s" % (slug[:40], media_id, fm), flush=True)
    except Exception as e:
        print("ERR %s | %s" % (slug[:40], e), flush=True)
    time.sleep(0.4)
print("done")
