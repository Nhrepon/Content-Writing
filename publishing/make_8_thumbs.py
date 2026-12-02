#!/usr/bin/env python3
"""Regenerate featured thumbnails for the 8 posts using the REAL make_thumb design,
then re-upload + re-attach. Fixes the previous mismatch (Pillow simple version).
"""
import base64, json, os, re, time, urllib.request, urllib.parse
import make_thumb

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

def api(path, method="GET", payload=None, timeout=90):
    body = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(SITE + path, data=body, method=method,
                               headers={"Authorization": AUTH, "User-Agent": "curl/8.9.1",
                                        "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=timeout) as x:
        return json.loads(x.read().decode())

# id, slug, title, spec
SPECS = [
 {"id": 829, "slug": "apple-watch-vs-garmin-which-is-better-for-fitness",
  "title": "Apple Watch vs Garmin: Which Is Better for Fitness in 2026",
  "badge": "FITNESS TECH 2026", "line1": "Apple Watch vs Garmin",
  "highlight": "Which is better for fitness?", "subtitle": "Two wearables, one winner — health tracking, battery, and price compared.",
  "cards": [["⌚","Apple Watch","Health focus"],["📊","Garmin","Athlete focus"],["🏆","Our verdict","Winner inside"]]},
 {"id": 615, "slug": "best-grip-strengtheners-for-forearm-and-hand-strength",
  "title": "Best Grip Strengtheners of 2026 for Forearm and Hand Strength",
  "badge": "STRENGTH GUIDE 2026", "line1": "Best Grip Strengtheners",
  "highlight": "For forearms & hands", "subtitle": "Build crushing grip strength and healthier wrists with the top tools.",
  "cards": [["💪","Grip trainers","Hand & forearm"],["🔩","Adjustable","All levels"],["🏆","Best pick","See the list"]]},
 {"id": 448, "slug": "how-to-do-kegels-properly-to-get-the-best-results-a-step-by-step-guide",
  "title": "How to Do Kegels Properly to Get the Best Results (Step by Step)",
  "badge": "FITNESS GUIDE 2026", "line1": "How to Do Kegels",
  "highlight": "Properly, step by step", "subtitle": "Master the technique, avoid common mistakes, and get real results.",
  "cards": [["🎯","Find the muscle","Get it right"],["📈","Daily routine","Build strength"],["✅","Full guide","Step by step"]]},
 {"id": 438, "slug": "kegel-ball-a-comprehensive-guide-to-its-uses-and-benefits",
  "title": "Kegel Ball: A Comprehensive Guide to Its Uses and Benefits",
  "badge": "WELLNESS GUIDE 2026", "line1": "Kegel Ball",
  "highlight": "Uses & benefits", "subtitle": "What a kegel ball is, how to use it safely, and who it helps.",
  "cards": [["⚪","Silicone balls","Start here"],["🔵","Weighted set","Progress"],["✔️","Technique","Do it right"]]},
 {"id": 428, "slug": "kegel8-side-effects-how-to-prevent-tips-tricks",
  "title": "Kegel8 Side Effects: How to Prevent Them (Tips & Tricks)",
  "badge": "WELLNESS GUIDE 2026", "line1": "Kegel8 Side Effects",
  "highlight": "How to prevent them", "subtitle": "What to know before you start — and how to stay safe.",
  "cards": [["⚠️","Side effects","What to know"],["🛡️","Prevention","Stay safe"],["✔️","Fixes","If it happens"]]},
 {"id": 425, "slug": "how-to-use-ben-wa-balls-comprehensive-guide-tips",
  "title": "How to Use Ben Wa Balls: Comprehensive Guide & Tips",
  "badge": "WELLNESS GUIDE 2026", "line1": "How to Use Ben Wa Balls",
  "highlight": "Complete guide", "subtitle": "Safe, effective use — and what to expect as you progress.",
  "cards": [["⚪","Choose your set","Sizing"],["🧭","Insert & wear","Comfort"],["📈","Build up","Progress"]]},
 {"id": 384, "slug": "kegel-exercises-for-men-benefits-and-how-to-do-them",
  "title": "Kegel Exercises for Men: Benefits and How to Do Them",
  "badge": "FITNESS GUIDE 2026", "line1": "Kegel Exercises for Men",
  "highlight": "Benefits & how to", "subtitle": "Strengthen your pelvic floor for better control and confidence.",
  "cards": [["💪","Strength","Pelvic floor"],["🎯","Control","Everyday"],["🏆","Routine","Follow along"]]},
 {"id": 339, "slug": "how-kegel-exercises-can-supercharge-male-sexual-performance-unlocking-the-secrets",
  "title": "How Kegel Exercises Can Supercharge Male Sexual Performance",
  "badge": "FITNESS GUIDE 2026", "line1": "The Secret to Better",
  "highlight": "Male performance", "subtitle": "How kegel exercises can supercharge your results and confidence.",
  "cards": [["⚡","Performance","What helps"],["📈","Consistency","Daily habit"],["🏆","Technique","Do it right"]]},
]

os.makedirs("thumbs8", exist_ok=True)
for s in SPECS:
    spec = {"id": s["id"], "badge": s["badge"], "line1": s["line1"], "highlight": s["highlight"],
            "subtitle": s["subtitle"], "cards": s["cards"], "footer": "smartlifehubs.nhrepon.com"}
    spec_path = os.path.join("thumbs8", s["slug"] + ".json")
    json.dump(spec, open(spec_path, "w", encoding="utf-8"))
    outp = os.path.join("thumbs8", s["slug"] + ".png")
    make_thumb.render(spec, outp)
    print("rendered", s["slug"][:45], "->", outp, flush=True)

# upload + attach
for s in SPECS:
    png = os.path.join("thumbs8", s["slug"] + ".png")
    with open(png, "rb") as fh:
        data = fh.read()
    r = urllib.request.Request(SITE + "/wp-json/wp/v2/media?alt_text=" + urllib.parse.quote(s["title"]),
                               data=data, method="POST")
    r.add_header("Authorization", AUTH)
    r.add_header("Content-Disposition", 'attachment; filename="%s.png"' % s["slug"])
    r.add_header("Content-Type", "image/png"); r.add_header("User-Agent", "curl/8.9.1")
    with urllib.request.urlopen(r, timeout=120) as x:
        media = json.loads(x.read().decode())
    mid = media["id"]
    api(f"/wp-json/wp/v2/posts/{s['id']}", method="PUT", payload={"featured_media": mid})
    print("attached %s -> featured_media=%s" % (s["slug"][:40], mid), flush=True)
    time.sleep(0.4)
print("done")
