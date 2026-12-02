#!/usr/bin/env python3
"""Add 8 sub-niche author personas (2nd wave) to split overloaded authors
(tommy 246, daniel 131, priya 127, james 76) down to ~30-75 posts each.

Same pattern as add_authors2.py: avatars + users + avatar media upload.
Ids 20-27 expected. Usage: python add_authors3.py
"""
import base64, json, os, secrets, string, urllib.request, urllib.parse, time
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(os.path.dirname(HERE), "wp.json"), encoding="utf-8"))[0]
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

AVATARS = {
    "simon-carter":     ("SC", (30, 64, 175), (23, 50, 140), "📱"),
    "julia-fernandez":  ("JF", (190, 24, 93), (157, 23, 77),  "🎧"),
    "aiden-murphy":     ("AM", (217, 119, 6), (180, 83, 9),   "🎁"),
    "ethan-reyes":      ("ER", (13, 148, 136), (11, 117, 108), "💰"),
    "sofia-marchetti":  ("SM", (220, 38, 38), (185, 28, 28),  "🏃"),
    "grace-okafor":     ("GO", (124, 45, 18), (94, 34, 14),   "☕"),
    "nathan-caldwell":  ("NC", (147, 51, 234), (126, 34, 206), "🏋"),
    "isla-moreau":      ("IM", (11, 132, 164), (12, 102, 128), "🍳"),
}
AUTHORS = [
    ("simon-carter", "Simon Carter", "simon@smartlifehubs.com",
     "Simon Carter is a mobile-tech reviewer at Smart Life Hubs. With six years testing "
     "smartphones, tablets, wearables, and chargers, he benchmarks battery life, charging "
     "speed, and daily durability rather than spec sheets, and separates genuinely useful "
     "smart-device features from gimmicks."),
    ("julia-fernandez", "Julia Fernandez", "julia@smartlifehubs.com",
     "Julia Fernandez is the audio editor at Smart Life Hubs. A former studio sound engineer, "
     "she evaluates headphones, earbuds, speakers, and soundbars with blind listening tests and "
     "measured frequency response, prioritising honest sound quality over marketing buzzwords."),
    ("aiden-murphy", "Aiden Murphy", "aiden@smartlifehubs.com",
     "Aiden Murphy is our gift-guides and buying-guides editor at Smart Life Hubs. With eight "
     "years in commerce journalism, he curates recommendations by real price tracking, warranty "
     "coverage, and reader feedback, so every pick earns its place at its price point."),
    ("ethan-reyes", "Ethan Reyes", "ethan@smartlifehubs.com",
     "Ethan Reyes reviews budget gear at Smart Life Hubs. He stress-tests value picks across "
     "the under-$100 to $300 tiers and reports what actually survives a year of daily use, "
     "flagging cheap-but-good finds and the 'savings' that are false economies."),
    ("sofia-marchetti", "Sofia Marchetti", "sofia@smartlifehubs.com",
     "Sofia Marchetti is a Level 2 run coach and our cardio and endurance editor at Smart Life "
     "Hubs. A marathoner with a sports-science background, she tests treadmills, jump ropes, "
     "rowing machines, and running gear against training data and real recovery, not lab "
     "brochures."),
    ("grace-okafor", "Grace Okafor", "grace@smartlifehubs.com",
     "Grace Okafor is a barista trainer and our coffee-and-beverage editor at Smart Life Hubs. "
     "Seven years behind the bar inform her reviews of espresso machines, kettles, grinders, "
     "and brewers, where repeatable extraction and easy cleaning matter more than chrome."),
    ("nathan-caldwell", "Nathan Caldwell", "nathan@smartlifehubs.com",
     "Nathan Caldwell is a powerlifting coach and our home-gym equipment editor at Smart Life "
     "Hubs. He tests dumbbells, benches, racks, resistance bands, and floor gear with load "
     "tolerances and build inspection, rating what keeps working safely under heavy weekly "
     "use in small spaces."),
    ("isla-moreau", "Isla Moreau", "isla@smartlifehubs.com",
     "Isla Moreau is a culinary-school graduate and our kitchen-appliance editor at Smart Life "
     "Hubs. She evaluates air fryers, blenders, cookware, and countertop tools with side-by-side "
     "cook tests and cleanup sessions, prioritising even results, durability, and honest "
     "countertop value."),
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
    json.dump(new_ids, open(os.path.join(HERE, "authors_created3.json"), "w"))
    print("new author ids:", new_ids)


if __name__ == "__main__":
    main()
