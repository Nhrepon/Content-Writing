#!/usr/bin/env python3
"""Render a 1280x720 thumbnail from a thumb spec JSON via headless Chrome.
Usage: python make_thumb.py <thumb_spec.json> <output.png>
v3: readability pass - bigger type, solid highlight, high contrast."""
import html, json, os, subprocess, sys

CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
W, H = 1280, 720

# Background palettes: (body gradient stops, accent1, accent2, accent3, badge_bg, badge_border, badge_text)
# Each thumb picks one deterministically from the spec id -> unique but stable per post.
PALETTES = [
    # 0: original navy/green
    {"grad": "#0b1220,#16233b,#0b1220", "a1": "34,197,94", "a2": "59,130,246", "a3": "168,85,247",
     "hl": "#4ade80", "badge_bg": "#14532d", "badge_border": "#22c55e", "badge_text": "#dcfce7"},
    # 1: deep purple/indigo
    {"grad": "#13091f,#241540,#13091f", "a1": "217,70,239", "a2": "99,102,241", "a3": "236,72,153",
     "hl": "#e879f9", "badge_bg": "#4a044e", "badge_border": "#d946ef", "badge_text": "#fae8ff"},
    # 2: teal/cyan ocean
    {"grad": "#04141a,#0b2833,#04141a", "a1": "20,184,166", "a2": "6,182,212", "a3": "34,211,238",
     "hl": "#5eead4", "badge_bg": "#134e4a", "badge_border": "#14b8a6", "badge_text": "#ccfbf1"},
    # 3: warm ember/amber
    {"grad": "#1c1006,#33210d,#1c1006", "a1": "245,158,11", "a2": "239,68,68", "a3": "251,191,36",
     "hl": "#fbbf24", "badge_bg": "#451a03", "badge_border": "#f59e0b", "badge_text": "#fef3c7"},
    # 4: forest green
    {"grad": "#061409,#0f2b18,#061409", "a1": "74,222,128", "a2": "132,204,22", "a3": "16,185,129",
     "hl": "#86efac", "badge_bg": "#14532d", "badge_border": "#4ade80", "badge_text": "#dcfce7"},
    # 5: crimson/rose
    {"grad": "#190510,#33091f,#190510", "a1": "244,63,94", "a2": "251,113,133", "a3": "249,168,37",
     "hl": "#fb7185", "badge_bg": "#4c0519", "badge_border": "#f43f5e", "badge_text": "#ffe4e6"},
    # 6: arctic slate/blue
    {"grad": "#050d18,#0e2033,#050d18", "a1": "56,189,248", "a2": "129,140,248", "a3": "96,165,250",
     "hl": "#7dd3fc", "badge_bg": "#082f49", "badge_border": "#38bdf8", "badge_text": "#e0f2fe"},
    # 7: olive/sand
    {"grad": "#12130a,#26281a,#12130a", "a1": "163,230,53", "a2": "250,204,21", "a3": "52,211,153",
     "hl": "#d9f99d", "badge_bg": "#1a2e05", "badge_border": "#a3e635", "badge_text": "#ecfccb"},
]

def esc(s):
    return html.escape(str(s), quote=True)

def build_html(d):
    cards = "".join(
        f'<div class="device-card"><div class="device-icon">{esc(e)}</div>'
        f'<div class="device-info"><div class="device-name">{esc(n)}</div>'
        f'<div class="device-saving">{esc(s)}</div></div></div>'
        for (e, n, s) in d["cards"]
    )
    # Deterministic random background: hash of the post id picks the palette,
    # so every thumb looks unique but re-renders stay consistent.
    pid = str(d.get("id", d.get("line1", "")))
    P = PALETTES[int(pid) % len(PALETTES)] if pid.isdigit() else PALETTES[sum(map(ord, pid)) % len(PALETTES)]
    grad = ",".join(f"{c} {p}" for c, p in zip(P["grad"].split(","), ("0%", "55%", "100%")))
    # Auto-fit headline so long titles never overflow the 1280px canvas.
    title_chars = len(d.get("line1", "")) + len(d.get("highlight", ""))
    h1_fs = 56 if title_chars <= 32 else (50 if title_chars <= 46 else 42)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=1280, height=720">
<title>thumb</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{
  width:1280px; height:720px;
  font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
  background:linear-gradient(135deg,{grad});
  display:flex; flex-direction:column; align-items:center; justify-content:center;
  overflow:hidden; position:relative;
}}
.bg-pattern {{ position:absolute; inset:0; pointer-events:none;
  background-image:
    radial-gradient(circle at 18% 82%, rgba({P['a1']},0.18) 0%, transparent 48%),
    radial-gradient(circle at 82% 18%, rgba({P['a2']},0.16) 0%, transparent 48%),
    radial-gradient(circle at 50% 50%, rgba({P['a3']},0.10) 0%, transparent 55%);
}}
.container {{ position:relative; z-index:1; text-align:center; padding:36px 56px; max-width:1160px; }}
.badge {{ display:inline-flex; align-items:center; gap:9px;
  background:{P['badge_bg']}; border:1.5px solid {P['badge_border']};
  border-radius:999px; padding:10px 26px; margin-bottom:22px;
  font-size:15px; font-weight:700; color:{P['badge_text']}; text-transform:uppercase; letter-spacing:0.6px; }}
.badge::before {{ content:''; width:9px; height:9px; background:{P['badge_border']}; border-radius:50%; }}
h1 {{ font-size:{h1_fs}px; font-weight:800; line-height:1.12; color:#ffffff;
  margin-bottom:18px; text-shadow:0 4px 26px rgba(0,0,0,0.55); letter-spacing:-0.5px; }}
h1 .highlight {{ color:{P['hl']}; text-shadow:0 2px 18px rgba(74,222,128,0.35); }}
.subtitle {{ font-size:23px; color:#cbd5e1; font-weight:400; margin-bottom:34px;
  max-width:940px; margin-left:auto; margin-right:auto; line-height:1.5; }}
.device-grid {{ display:flex; gap:16px; justify-content:center; flex-wrap:wrap; }}
.device-card {{ background:rgba(10,17,32,0.88); border:1.5px solid rgba(148,163,184,0.22);
  border-radius:18px; padding:18px 22px; display:flex; align-items:center; gap:14px; }}
.device-icon {{ width:54px; height:54px; border-radius:14px; display:flex;
  align-items:center; justify-content:center; font-size:26px; flex-shrink:0;
  box-shadow:0 4px 14px rgba(0,0,0,0.35); }}
.device-card:nth-child(1) .device-icon {{ background:linear-gradient(135deg,#22c55e,#15803d); }}
.device-card:nth-child(2) .device-icon {{ background:linear-gradient(135deg,#3b82f6,#1d4ed8); }}
.device-card:nth-child(3) .device-icon {{ background:linear-gradient(135deg,#f59e0b,#b45309); }}
.device-card:nth-child(4) .device-icon {{ background:linear-gradient(135deg,#a855f7,#7e22ce); }}
.device-info {{ text-align:left; }}
.device-name {{ font-size:16px; font-weight:700; color:#f8fafc; margin-bottom:3px; }}
.device-saving {{ font-size:13px; color:#4ade80; font-weight:600; }}
.footer {{ position:absolute; bottom:30px; left:50%; transform:translateX(-50%);
  display:flex; align-items:center; gap:10px; color:#94a3b8; font-size:14px; font-weight:600; }}
.footer-icon {{ width:22px; height:22px; opacity:0.8; }}
</style></head>
<body>
<div class="bg-pattern"></div>
<div class="container">
  <div class="badge">{esc(d['badge'])}</div>
  <h1>{esc(d['line1'])}<br><span class="highlight">{esc(d['highlight'])}</span></h1>
  <p class="subtitle">{esc(d['subtitle'])}</p>
  <div class="device-grid">{cards}</div>
</div>
<div class="footer">
  <svg class="footer-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
    <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
  <span>{esc(d['footer'])}</span>
</div>
</body></html>"""

def render(spec, out_png):
    hpath = out_png.rsplit(".", 1)[0] + ".html"
    with open(hpath, "w", encoding="utf-8") as f:
        f.write(build_html(spec))
    html_path = os.path.abspath(hpath)
    png_path = os.path.abspath(out_png)
    subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu",
                    "--hide-scrollbars", f"--window-size={W},{H}",
                    f"--screenshot={png_path}",
                    "file:///" + html_path.replace("\\", "/")],
                   check=True, capture_output=True, timeout=120)
    os.remove(hpath)
    return out_png

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    render(spec, sys.argv[2])
    print("OK", sys.argv[2])
