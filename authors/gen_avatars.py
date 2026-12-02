#!/usr/bin/env python3
"""Generate clean 512x512 monogram avatars for the author personas (Pillow).
Each: solid brand-color gradient bg + large white initials + a small niche icon.
"""
import os
from PIL import Image, ImageDraw, ImageFont

AUTHORS = {
    "fitness":  {"initials": "JM", "color": (34, 197, 94),  "accent": (22, 163, 74)},
    "smart-home": {"initials": "KL", "color": (37, 99, 235), "accent": (29, 78, 216)},
    "eco":      {"initials": "SR", "color": (16, 122, 124), "accent": (14, 116, 118)},
    "beauty":   {"initials": "AE", "color": (219, 39, 119), "accent": (190, 24, 93)},
    "health":   {"initials": "RD", "color": (202, 138, 4),  "accent": (161, 98, 7)},
    "geek":     {"initials": "TP", "color": (124, 58, 237), "accent": (109, 40, 217)},
}
ICONS = {"fitness": "🏋", "smart-home": "🏠", "eco": "🌿", "beauty": "✨", "health": "❤", "geek": "💻"}
W = H = 512
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "avatars")
os.makedirs(OUT, exist_ok=True)
# Windows font that supports bold + rounded look
FONT = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_ICON = r"C:\Windows\Fonts\seguiemj.ttf"

def font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except Exception:
        return ImageFont.load_default()

def font_icon(size):
    try:
        return ImageFont.truetype(FONT_ICON, size)
    except Exception:
        return None

for key, d in AUTHORS.items():
    img = Image.new("RGB", (W, H), d["color"])
    dr = ImageDraw.Draw(img)
    # vertical gradient from accent -> color
    for y in range(H):
        t = y / H
        r = int(d["color"][0] * t + d["accent"][0] * (1 - t))
        g = int(d["color"][1] * t + d["accent"][1] * (1 - t))
        b = int(d["color"][2] * t + d["accent"][2] * (1 - t))
        dr.line([(0, y), (W, y)], fill=(r, g, b))
    # translucent circle accent
    dr.ellipse([-60, H - 240, 160, H + 60], fill=(255, 255, 255, 20), outline=None)
    # large initials centered
    f = font(200)
    bbox = dr.textbbox((0, 0), d["initials"], font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (W - tw) / 2 - bbox[0]
    y = (H - th) / 2 - 20 - bbox[1]
    dr.text((x, y), d["initials"], font=f, fill=(255, 255, 255))
    # niche emoji at bottom-right
    fi = font_icon(72)
    if fi:
        dr.text((W - 108, H - 128), ICONS[key], font=fi, fill=(255, 255, 255, 40), embedded_color=True)
    img.save(os.path.join(OUT, f"avatar_{key}.png"))
    print("saved", key)
print("done", len(AUTHORS))