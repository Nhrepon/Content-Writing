#!/usr/bin/env python3
"""Render rich HTML thumbnails (1280x720) via headless Chrome, modeled on the
attached thumbnail.html design, for all 20 posts. Upload + set as featured."""
import base64, json, os, re, subprocess, urllib.request, urllib.error, html, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, "wp_config.json")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
W, H = 1280, 720

# id -> dict(badge, line1, highlight, subtitle, footer, cards=[(emoji,name,stat),...])
POSTS = {
111: dict(badge="FITNESS GUIDE 2026",
    line1="Best Jump Rope of 2026:",
    highlight="9 Top Picks Ranked",
    subtitle="Speed, CrossFit, boxing & beginners \u2014 tested and ranked.",
    footer="Data-driven picks \u00b7 2026",
    cards=[("\U0001F3C5","Crossrope Get Lean","Best overall"),
           ("\u26A1","EliteSRS Surge","Best speed"),
           ("\U0001F3AF","Rx Smart Gear","Best boxing"),
           ("\U0001F4B0","Amazon Basics","Best budget")]),
68: dict(badge="SMART KITCHEN",
    line1="Smart Kitchen Gadgets",
    highlight="That Save 5 Hours/Week",
    subtitle="The tools that actually earn their plug.",
    footer="Based on real use \u00b7 2026",
    cards=[("\U0001F372","Smart Instant Pot","Cooks 90\u219225 min"),
           ("\U0001F4C5","Meal Planner","Kills decision fatigue"),
           ("\U0001F916","Robot Vac-Mop","Auto floor clean"),
           ("\u2696\uFE0F","Smart Scale","No dish faff")]),
66: dict(badge="LIFE HACKS",
    line1="25 Life Hacks Using",
    highlight="Gadgets You Own",
    subtitle="Phone, laptop, earbuds \u2014 put them to work.",
    footer="No new device required",
    cards=[("\U0001F3A7","Voice Timers","Hands-free cooking"),
           ("\U0001F4CB","Clipboard History","Stop re-copying"),
           ("\U0001F50C","Smart Plug","Voice-control any lamp"),
           ("\U0001F4E1","Phone Hotspot","Backup internet")]),
64: dict(badge="FITNESS TECH",
    line1="Fitness Tech Meets",
    highlight="Smart Home Tracking",
    subtitle="One ecosystem, your whole day tracked.",
    footer="Unified health data \u00b7 2026",
    cards=[("\u231A","Wearable","Steps, HR, sleep"),
           ("\u2696\uFE0F","Smart Scale","Auto weigh-in"),
           ("\U0001F4A1","Light Reminders","Stand-up nudge"),
           ("\U0001F6CF\uFE0F","Sleep Tracker","Better recovery")]),
62: dict(badge="REMOTE WORK",
    line1="Ultimate Smart Home Setup",
    highlight="Under $500",
    subtitle="Wi-Fi, focus, and comfort \u2014 on autopilot.",
    footer="Under $500 build \u00b7 2026",
    cards=[("\U0001F4F6","Mesh Wi-Fi","Zoom-proof net"),
           ("\U0001F3A7","ANC Earbuds","Focus in chaos"),
           ("\U0001F4A1","Smart Bulbs","Task + wake light"),
           ("\U0001F50C","Smart Plugs","Automate coffee")]),
60: dict(badge="BUYING GUIDE",
    line1="Mechanical vs Membrane:",
    highlight="Which To Buy?",
    subtitle="Feel, noise, price \u2014 the clear verdict.",
    footer="Honest comparison \u00b7 2026",
    cards=[("\u2328\uFE0F","Mechanical","50M+ keypresses"),
           ("\U0001F50A","Membrane","Quiet & cheap"),
           ("\U0001F534","Red Switch","Smooth gaming"),
           ("\U0001F7E4","Brown Switch","All-rounder")]),
58: dict(badge="TRAVEL GEAR",
    line1="Best Portable Chargers",
    highlight="Lightweight Travel Picks",
    subtitle="Fast, flight-safe, bag-friendly.",
    footer="Flight-safe \u00b7 under 100Wh",
    cards=[("\U0001F50B","5,000 mAh","Featherlight top-up"),
           ("\u26A1","10,000 mAh","2 charges, sweet spot"),
           ("\U0001F50C","Built-in Cable","Nothing to lose"),
           ("\u2708\uFE0F","Flight-Safe","Under 100 Wh")]),
56: dict(badge="HOW-TO",
    line1="Extend Laptop Battery:",
    highlight="12 Real Fixes",
    subtitle="Make it last years, not months.",
    footer="Real fixes, not myths",
    cards=[("\U0001F50B","20\u201380% Rule","Best for cells"),
           ("\U0001F321\uFE0F","Avoid Heat","Battery kryptonite"),
           ("\U0001F4A1","Lower Brightness","Hours more life"),
           ("\U0001F634","Aggressive Sleep","Idle = saved")]),
54: dict(badge="AUDIO 2026",
    line1="Best Budget Earbuds",
    highlight="That Rival AirPods",
    subtitle="90% of the experience, fraction of price.",
    footer="Value picks \u00b7 2026",
    cards=[("\U0001F3A7","$50 ANC","Best value"),
           ("\U0001F50A","$60 Sound","Brighter audio"),
           ("\U0001F50B","$40 Battery","10hr+ per charge"),
           ("\U0001F916","$55 Android","Fast Pair")]),
52: dict(badge="SMART HOME",
    line1="Smart LED Strip Lights:",
    highlight="Only Guide You Need",
    subtitle="Density, RGBIC, adhesive \u2014 decoded.",
    footer="No jargon \u00b7 2026",
    cards=[("\U0001F4A1","60/m RGBIC","Smooth + effects"),
           ("\U0001F4CF","Measure 2x","Cut once"),
           ("\U0001F9F1","Good Adhesive","Sticks for years"),
           ("\U0001F50C","App Routines","Movie mode")]),
50: dict(badge="ROBOTICS",
    line1="Robot Vacuum Under $200",
    highlight="That Doesn't Suck",
    subtitle="2026 picks that actually clean.",
    footer="Tested picks \u00b7 2026",
    cards=[("\U0001F916","$180 Gyro Bot","Best overall"),
           ("\U0001F415","4,000 Pa","Pet hair beast"),
           ("\U0001F3E0","$120 Compact","Small spaces"),
           ("\U0001F9F9","Vac+Mop","Dust + smudge")]),
48: dict(badge="SMART HOME",
    line1="Best Smart Plugs for",
    highlight="Alexa & Google",
    subtitle="Honest comparison, no hub needed.",
    footer="Works with both \u00b7 2026",
    cards=[("\U0001F50C","Tapo/Kasa","Reliable, no hub"),
           ("\U0001F4B2","Wyze","Lowest cost"),
           ("\U0001F4CA","Energy Monitor","Find vampires"),
           ("\U0001F310","Matter","Future-proof")]),
46: dict(badge="AUTOMATION",
    line1="Automate Your",
    highlight="Morning Routine",
    subtitle="Under $100, ten minutes of setup.",
    footer="Under $100 build",
    cards=[("\U0001F514","Smart Speaker","Your alarm brain"),
           ("\u2615","Coffee Plug","Auto-start"),
           ("\U0001F4A1","Wake Bulb","Sunrise ramp"),
           ("\U0001F5E3\uFE0F","\u201cGood Morning\u201d","One phrase")]),
35: dict(badge="HOME GYM",
    line1="Build a Garage Gym",
    highlight="Under $300",
    subtitle="Smart devices keep you consistent.",
    footer="Under $300 build \u00b7 2026",
    cards=[("\U0001F3CB\uFE0F","Adjustable DBs","Strength"),
           ("\U0001F50A","Smart Speaker","Your coach"),
           ("\U0001F4CA","Fitness Watch","Tracks recovery"),
           ("\U0001FAA2","Jump Rope","Cardio")]),
70: dict(badge="ECO-FRIENDLY",
    line1="Eco-Friendly Smart Devices",
    highlight="That Cut Your Power Bill",
    subtitle="Real savings, ranked by impact.",
    footer="Based on real utility data \u00b7 2026",
    cards=[("\U0001F321\uFE0F","Smart Thermostat","~$100\u2013200/yr"),
           ("\U0001F50C","Smart Power Strip","~$20\u201360/yr"),
           ("\U0001F4A1","Smart LED Bulbs","~$5\u201315/bulb"),
           ("\U0001F4CA","Energy Monitor","Find hidden waste")]),
31: dict(badge="ECO-FRIENDLY",
    line1="Eco-Friendly Household",
    highlight="Products That Save Money",
    subtitle="Green choices that pay you back.",
    footer="Saves money \u00b7 2026",
    cards=[("\U0001F9F4","Refillables","Cut repeat buys"),
           ("\U0001F4A1","LED Everywhere","Lower bills"),
           ("\U0001F6BF","Low-Flow Shower","Water + heat"),
           ("\u267B\uFE0F","Compost Bin","Less trash fees")]),
37: dict(badge="FITNESS TECH",
    line1="10 Fitness Gadgets That",
    highlight="Sync With Health Apps",
    subtitle="Apple Health & Google Fit, unified.",
    footer="Cross-platform \u00b7 2026",
    cards=[("\u231A","Smartwatch","Central hub"),
           ("\u2696\uFE0F","Smart Scale","Auto-sync weight"),
           ("\U0001F6B2","Smart Bike","HR to app"),
           ("\U0001F48D","Smart Ring","Sleep + HR")]),
28: dict(badge="HOME GYM",
    line1="Best Smart Home Gym",
    highlight="For Small Apartments",
    subtitle="2026 picks that fold away.",
    footer="Space-saving \u00b7 2026",
    cards=[("\U0001F6B2","Foldable Bike","Tucks in closet"),
           ("\U0001F7E3","Smart Mirror","Guided classes"),
           ("\U0001F7E2","Adjustable Bench","Multi-use"),
           ("\U0001F50A","Speaker","Counts reps")]),
25: dict(badge="FITNESS",
    line1="10-Minute Morning",
    highlight="Fitness Routine",
    subtitle="Busy pro? Done before email.",
    footer="No equipment needed",
    cards=[("\U0001F938","Bodyweight","No equipment"),
           ("\u23F1\uFE0F","10-Min Format","3 rounds"),
           ("\U0001F50A","Smart Speaker","Timer + coach"),
           ("\U0001F4C8","Track via Watch","See progress")]),
1: dict(badge="BUYING GUIDE",
    line1="Walking Pad vs Treadmill:",
    highlight="Which Is Better?",
    subtitle="For a home office \u2014 the real answer.",
    footer="Honest verdict \u00b7 2026",
    cards=[("\U0001F45F","Walking Pad","Fits under desk"),
           ("\U0001F3C3","Treadmill","Full workouts"),
           ("\U0001FAB5","Quiet & Slim","Pad wins"),
           ("\U0001F4AA","Incline & Speed","Mill wins")]),
}

def esc(s):
    return html.escape(s, quote=True)

def build_html(d):
    cards = "".join(
        f'<div class="device-card"><div class="device-icon">{esc(e)}</div>'
        f'<div class="device-info"><div class="device-name">{esc(n)}</div>'
        f'<div class="device-saving">{esc(s)}</div></div></div>'
        for (e, n, s) in d["cards"]
    )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=1280, height=720">
<title>thumb</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{
  width:1280px; height:720px;
  font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
  background:linear-gradient(135deg,#0f172a 0%,#1e293b 50%,#0f172a 100%);
  display:flex; flex-direction:column; align-items:center; justify-content:center;
  overflow:hidden; position:relative;
}}
.bg-pattern {{ position:absolute; inset:0;
  background-image:
    radial-gradient(circle at 20% 80%, rgba(34,197,94,0.15) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(59,130,246,0.15) 0%, transparent 50%),
    radial-gradient(circle at 50% 50%, rgba(168,85,247,0.08) 0%, transparent 60%);
  pointer-events:none; }}
.bg-pattern::before {{ content:''; position:absolute; inset:0;
  background-image:url("data:image/svg+xml,%3Csvg viewBox='0 0 400 400' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  opacity:0.03; pointer-events:none; }}
.container {{ position:relative; z-index:1; text-align:center; padding:40px 60px; max-width:1180px; }}
.badge {{ display:inline-flex; align-items:center; gap:8px;
  background:rgba(34,197,94,0.2); border:1px solid rgba(34,197,94,0.4);
  border-radius:999px; padding:10px 24px; margin-bottom:24px;
  font-size:14px; font-weight:600; color:#86efac; text-transform:uppercase; letter-spacing:0.5px; }}
.badge::before {{ content:''; width:8px; height:8px; background:#22c55e; border-radius:50%; }}
h1 {{ font-size:56px; font-weight:800; line-height:1.15; color:#f8fafc;
  margin-bottom:16px; text-shadow:0 4px 24px rgba(0,0,0,0.4); }}
h1 .highlight {{ background:linear-gradient(135deg,#22c55e 0%,#3b82f6 50%,#a855f7 100%);
  -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }}
.subtitle {{ font-size:22px; color:#94a3b8; font-weight:400; margin-bottom:32px;
  max-width:900px; margin-left:auto; margin-right:auto; line-height:1.5; }}
.device-grid {{ display:flex; gap:16px; justify-content:center; flex-wrap:wrap; margin-top:8px; }}
.device-card {{ background:rgba(15,23,42,0.8); border:1px solid rgba(148,163,184,0.15);
  border-radius:16px; padding:16px 20px; display:flex; align-items:center; gap:12px;
  backdrop-filter:blur(10px); }}
.device-icon {{ width:48px; height:48px; border-radius:12px; display:flex;
  align-items:center; justify-content:center; font-size:22px; flex-shrink:0; }}
.device-card:nth-child(1) .device-icon {{ background:linear-gradient(135deg,#22c55e,#16a34a); }}
.device-card:nth-child(2) .device-icon {{ background:linear-gradient(135deg,#3b82f6,#2563eb); }}
.device-card:nth-child(3) .device-icon {{ background:linear-gradient(135deg,#f59e0b,#d97706); }}
.device-card:nth-child(4) .device-icon {{ background:linear-gradient(135deg,#a855f7,#9333ea); }}
.device-info {{ text-align:left; }}
.device-name {{ font-size:14px; font-weight:600; color:#f1f5f9; margin-bottom:2px; }}
.device-saving {{ font-size:12px; color:#22c55e; font-weight:500; }}
.footer {{ position:absolute; bottom:32px; left:50%; transform:translateX(-50%);
  display:flex; align-items:center; gap:12px; color:#64748b; font-size:13px; font-weight:500; }}
.footer-icon {{ width:20px; height:20px; opacity:0.7; }}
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

def render(html_path, png_path):
    png_path = os.path.abspath(png_path)
    html_path = os.path.abspath(html_path)
    subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu",
                    "--hide-scrollbars", f"--window-size={W},{H}",
                    f"--screenshot={png_path}",
                    "file:///" + html_path.replace("\\", "/")],
                   check=True, capture_output=True, timeout=120)

def get_title(pid):
    cfg = json.load(open(CFG)); auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()
    req = urllib.request.Request(cfg["site_url"].rstrip("/") + f"/wp-json/wp/v2/posts/{pid}?context=edit&_fields=title")
    req.add_header("Authorization","Basic "+auth)
    with urllib.request.urlopen(req, timeout=30) as r:
        return re.sub("<[^>]+>","",json.loads(r.read()).get("title",{}).get("rendered",""))

def upload_and_feature(png, pid):
    cfg = json.load(open(CFG)); auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()
    site = cfg["site_url"].rstrip("/")
    with open(png,"rb") as f: data=f.read()
    req = urllib.request.Request(site+"/wp-json/wp/v2/media", data=data, method="POST")
    req.add_header("Authorization","Basic "+auth)
    req.add_header("Content-Disposition", f'attachment; filename="{os.path.basename(png)}"')
    req.add_header("Content-Type","image/png")
    with urllib.request.urlopen(req, timeout=60) as r: mid=json.loads(r.read())["id"]
    req2 = urllib.request.Request(site+f"/wp-json/wp/v2/posts/{pid}",
        data=json.dumps({"featured_media":mid}).encode(), method="POST")
    req2.add_header("Authorization","Basic "+auth)
    req2.add_header("Content-Type","application/json")
    with urllib.request.urlopen(req2, timeout=30) as r:
        return mid, json.loads(r.read()).get("link")

if __name__ == "__main__":
    ok=0; fails=[]
    for pid, d in POSTS.items():
        try:
            title = get_title(pid)  # used only to confirm post exists
            hpath = os.path.join(HERE, f"design_{pid}.html")
            ppath = os.path.join(HERE, f"design_{pid}.png")
            open(hpath,"w",encoding="utf-8").write(build_html(d))
            render(hpath, ppath)
            mid, link = upload_and_feature(ppath, pid)
            print(f"[{pid}] OK thumb id={mid} | {link}")
            ok+=1
        except Exception as e:
            print(f"[{pid}] ERROR: {e}")
            fails.append(pid)
    print(f"DONE {ok}/{len(POSTS)}  fails={fails if fails else 'none'}")
