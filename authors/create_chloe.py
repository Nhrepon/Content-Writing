#!/usr/bin/env python3
"""Create chloe-hart (pet care editor) + avatar. One-off wave-3 author."""
import base64, json, os, secrets, string, urllib.request, urllib.parse, time
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(os.path.dirname(HERE), "wp.json"), encoding="utf-8"))[0]
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

NAME, UNAME, EMAIL = "Chloe Hart", "chloe-hart", "chloe@smartlifehubs.com"
BIO = ("Chloe Hart is a registered veterinary technician and our pet-care editor at Smart Life "
       "Hubs. She reviews dog and cat gear, reptile and aquarium setups, and training tools with "
       "safety certifications and real behavioural evidence in mind, prioritising what keeps "
       "animals comfortable and owners sane.")
INI, COLOR, ACCENT, ICON = "CH", (180, 83, 9), (146, 64, 14), "🐕"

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


img = Image.new("RGB", (W, H), COLOR)
dr = ImageDraw.Draw(img)
for y in range(H):
    t = y / H
    dr.line([(0, y), (W, y)], fill=(int(COLOR[0] * t + ACCENT[0] * (1 - t)),
                                    int(COLOR[1] * t + ACCENT[1] * (1 - t)),
                                    int(COLOR[2] * t + ACCENT[2] * (1 - t))))
dr.ellipse([-60, H - 240, 160, H + 60], fill=(255, 255, 255, 20))
f = font(200)
bbox = dr.textbbox((0, 0), INI, font=f)
dr.text(((W - (bbox[2] - bbox[0])) / 2 - bbox[0], (H - (bbox[3] - bbox[1])) / 2 - 20 - bbox[1]),
        INI, font=f, fill=(255, 255, 255))
fi = font_icon(72)
if fi:
    dr.text((W - 108, H - 128), ICON, font=fi, fill=(255, 255, 255, 40), embedded_color=True)
png = os.path.join(OUT, f"avatar_{UNAME}.png")
img.save(png)
print("avatar saved:", png)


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


_, users = api("/wp-json/wp/v2/users?per_page=100&_fields=id,slug")
have = {u["slug"]: u["id"] for u in users}
if UNAME in have:
    print(f"{UNAME} exists id {have[UNAME]}")
else:
    pw = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(20))
    code, r = api("/wp-json/wp/v2/users", method="POST",
                  payload={"username": UNAME, "name": NAME, "email": EMAIL,
                           "password": pw, "roles": ["author"], "description": BIO})
    print("created" if code in (200, 201) else f"FAIL {code} {r}", UNAME, "-> id", r.get("id") if isinstance(r, dict) else r)

with open(png, "rb") as f:
    data = f.read()
r = urllib.request.Request(SITE + "/wp-json/wp/v2/media?alt_text=" + urllib.parse.quote("Author avatar"),
                           data=data, method="POST")
r.add_header("Authorization", AUTH)
r.add_header("Content-Disposition", f'attachment; filename="{os.path.basename(png)}"')
r.add_header("Content-Type", "image/png")
r.add_header("User-Agent", "curl/8.9.1")
try:
    with urllib.request.urlopen(r, timeout=120) as x:
        m = json.loads(x.read().decode())
        print(f"avatar media {m['id']} {m['source_url']}")
except urllib.error.HTTPError as e:
    print("avatar FAIL", e.code, e.read().decode()[:200])
