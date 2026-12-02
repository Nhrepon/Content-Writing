#!/usr/bin/env python3
"""Add 8 new niche author personas: generate avatars, create users, upload avatars.

Extends the original 8 (ids 4-11) with niche-matched authors for uncovered
content clusters. Uses wp.json (entry [0]) creds. Idempotent per username.

Usage: python add_authors2.py
"""
import base64, json, os, secrets, string, urllib.request, urllib.parse, time
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(os.path.dirname(HERE), "wp.json"), encoding="utf-8"))[0]
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

# username -> (initials, color, accent, emoji) — same scheme as gen_avatars.py
AVATARS = {
    "maya-lindstrom":   ("ML", (5, 150, 105), (4, 120, 84),  "🏕"),
    "lucas-bennett":    ("LB", (13, 148, 136), (15, 118, 110), "✈"),
    "hannah-brooks":    ("HB", (225, 29, 72), (190, 18, 60),  "👶"),
    "elena-rodriguez":  ("ER", (79, 70, 229), (67, 56, 202),  "🩺"),
    "marcus-webb":      ("MW", (109, 40, 217), (91, 33, 182), "🎮"),
    "olivia-grant":     ("OG", (101, 163, 13), (77, 124, 15), "🌱"),
    "david-kim":        ("DK", (15, 118, 110), (13, 100, 92), "🚗"),
    "tobias-werner":    ("TW", (234, 88, 12), (194, 65, 12),  "📷"),
}
AUTHORS = [
    ("maya-lindstrom", "Maya Lindström", "maya@smartlifehubs.com",
     "Maya Lindström is an outdoor gear engineer and lead camping editor at Smart Life Hubs. "
     "A decade of field testing tents, cookware, and shelters across alpine and coastal conditions "
     "shapes her reviews, which focus on pack weight, real durability, and weatherproofing that "
     "survives actual trips rather than product photos."),
    ("lucas-bennett", "Lucas Bennett", "lucas@smartlifehubs.com",
     "Lucas Bennett is a travel writer and carry-on-only advocate at Smart Life Hubs. "
     "With 30+ countries covered on single-bag trips, he benchmarks luggage, eSIMs, adapters, and "
     "packing gear against airline limits and real airport stress tests, prioritising durability "
     "and cost per trip over marketing claims."),
    ("hannah-brooks", "Hannah Brooks", "hannah@smartlifehubs.com",
     "Hannah Brooks is a registered paediatric nurse and family-gear editor at Smart Life Hubs. "
     "Seven years of newborn and toddler care inform her reviews of monitors, car seats, strollers, "
     "and feeding equipment, where safety certifications and real parent usability matter more "
     "than feature lists."),
    ("elena-rodriguez", "Elena Rodriguez", "elena@smartlifehubs.com",
     "Elena Rodriguez is a geriatric care specialist and senior-tech editor at Smart Life Hubs. "
     "Drawing on 12 years of home-care work, she evaluates medical alerts, mobility aids, hearing "
     "devices, and medication tools with a focus on fall prevention, ease of use, and honest "
     "value for ageing adults and their families."),
    ("marcus-webb", "Marcus Webb", "marcus@smartlifehubs.com",
     "Marcus Webb is a PC builder and former competitive esports player at Smart Life Hubs. "
     "He benchmarks gaming laptops, GPUs, peripherals, and streaming gear at 1080p and 1440p, "
     "publishing frame-rate data and part-compatibility notes rather than spec-sheet summaries."),
    ("olivia-grant", "Olivia Grant", "olivia@smartlifehubs.com",
     "Olivia Grant is a horticulturist and garden-tech editor at Smart Life Hubs. "
     "With a degree in plant science and 8 years running community and home gardens, she tests "
     "mowers, irrigation, grow lights, and greenhouse gear against real soil, climate, and "
     "seasonal conditions, with practical guidance for small spaces."),
    ("david-kim", "David Kim", "david@smartlifehubs.com",
     "David Kim is an automotive technician and EV/cycling editor at Smart Life Hubs. "
     "A former dealership service lead, he reviews dashcams, chargers, jump starters, e-bikes, "
     "and car accessories from a working mechanic's perspective: installation effort, real-world "
     "range, and long-term reliability over headline specs."),
    ("tobias-werner", "Tobias Werner", "tobias@smartlifehubs.com",
     "Tobias Werner is a photographer and maker at Smart Life Hubs. "
     "He reviews cameras, drones, 3D printers, laser engravers, and creative tools with test "
     "prints, sample images, and measured tolerances, covering both hobbyist budgets and "
     "professional workflows."),
]

W = H = 512
OUT = os.path.join(HERE, "avatars")
os.makedirs(OUT, exist_ok=True)
FONT = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_ICON = r"C:\Windows\Fonts\seguiemj.ttf"


def font(s):
    try:
        return ImageFont.truetype(FONT, s)
    except Exception:
        return ImageFont.load_default()


def font_icon(s):
    try:
        return ImageFont.truetype(FONT_ICON, s)
    except Exception:
        return None


def gen_avatars():
    for key, (ini, color, accent, icon) in AVATARS.items():
        img = Image.new("RGB", (W, H), color)
        dr = ImageDraw.Draw(img)
        for y in range(H):
            t = y / H
            dr.line([(0, y), (W, y)], fill=(int(color[0] * t + accent[0] * (1 - t)),
                                            int(color[1] * t + accent[1] * (1 - t)),
                                            int(color[2] * t + accent[2] * (1 - t))))
        dr.ellipse([-60, H - 240, 160, H + 60], fill=(255, 255, 255, 20))
        f = font(200)
        bbox = dr.textbbox((0, 0), ini, font=f)
        x = (W - (bbox[2] - bbox[0])) / 2 - bbox[0]
        y = (H - (bbox[3] - bbox[1])) / 2 - 20 - bbox[1]
        dr.text((x, y), ini, font=f, fill=(255, 255, 255))
        fi = font_icon(72)
        if fi:
            dr.text((W - 108, H - 128), icon, font=fi, fill=(255, 255, 255, 40), embedded_color=True)
        img.save(os.path.join(OUT, f"avatar_{key}.png"))
        print("avatar saved:", key)


def api(path, method="GET", payload=None, retries=3):
    body = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(SITE + path, data=body, method=method,
                               headers={"Authorization": AUTH, "User-Agent": "curl/8.9.1",
                                        "Content-Type": "application/json"})
    for i in range(retries):
        try:
            with urllib.request.urlopen(r, timeout=60) as x:
                return x.status, json.loads(x.read().decode())
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")[:200]
        except Exception as e:
            if i < retries - 1:
                time.sleep(3); continue
            return 500, str(e)


def upload_media(png):
    with open(png, "rb") as f:
        data = f.read()
    r = urllib.request.Request(SITE + "/wp-json/wp/v2/media?alt_text=" + urllib.parse.quote("Author avatar"),
                               data=data, method="POST")
    r.add_header("Authorization", AUTH)
    r.add_header("Content-Disposition", 'attachment; filename="%s"' % os.path.basename(png))
    r.add_header("Content-Type", "image/png")
    r.add_header("User-Agent", "curl/8.9.1")
    try:
        with urllib.request.urlopen(r, timeout=120) as x:
            return x.status, json.loads(x.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:200]


def main():
    gen_avatars()
    _, users = api("/wp-json/wp/v2/users?per_page=100&_fields=id,slug")
    have = {u["slug"]: u["id"] for u in users}
    new_ids = {}
    for uname, name, email, bio in AUTHORS:
        if uname in have:
            print(f"{uname} exists id {have[uname]} — skip"); new_ids[uname] = have[uname]; continue
        pw = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(20))
        code, r = api("/wp-json/wp/v2/users", method="POST",
                      payload={"username": uname, "name": name, "email": email,
                               "password": pw, "roles": ["author"], "description": bio})
        if code in (200, 201):
            new_ids[uname] = r["id"]; print("created", uname, "-> id", r["id"])
        else:
            print("FAIL", uname, code, r)
        time.sleep(0.2)
    for uname in AVATARS:
        code, m = upload_media(os.path.join(OUT, f"avatar_{uname}.png"))
        if code == 201:
            print(f"{uname}: avatar media {m['id']} {m['source_url']}")
        else:
            print(f"{uname}: avatar FAIL {code} {str(m)[:120]}")
        time.sleep(0.3)
    json.dump(new_ids, open(os.path.join(HERE, "authors_created2.json"), "w"))
    print("new author ids:", new_ids)


if __name__ == "__main__":
    main()
