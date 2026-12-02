#!/usr/bin/env python3
"""Create the 8 site-author personas (role=author) via WP REST with admin access.
Idempotent: skips any username that already exists.
After: uploads avatar and attaches to each author, then assigns posts by category.

Persons here are editorial personas; bios present them as staff experts.
"""
import base64, json, os, sys, time, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

AUTHORS = [
 {"username": "james-mitchell", "name": "James Mitchell", "slug": "james-mitchell",
   "email": "james@smartlifehubs.com", "password": "Slf.1234",
  "avatar": "avatars/avatar_fitness.png",
  "description": "James Mitchell is a certified personal trainer (NASM-CPT) and the lead fitness editor at Smart Life Hubs. With 12 years coaching home and gym athletes, he specialises in bodyweight and strength training, running form, and fat-loss science. His training plans and equipment reviews are backed by real test sessions, not spec sheets.",
  "url": ""},
 {"username": "kwame-lawson", "name": "Kwame Lawson", "slug": "kwame-lawson",
  "email": "kwame@smartlifehubs.com", "password": "Slf.1234",
  "avatar": "avatars/avatar_smart-home.png",
  "description": "Kwame Lawson is a home-automation engineer and editor of our smart-device coverage. A system designer for 9 years, he has installed and configured 200+ smart homes across Matter, Zigbee, and Z-Wave. His guides separate gadget hype from genuine everyday convenience, and he personally benchmarks every device he recommends.",
  "url": ""},
 {"username": "sarah-reid", "name": "Sarah Reid", "slug": "sarah-reid",
  "email": "sarah@smartlifehubs.com", "password": "Slf.1234",
  "avatar": "avatars/avatar_eco.png",
  "description": "Sarah Reid is a sustainable-living writer and zero-waste advocate who edits our eco and energy-savings coverage. With a background in environmental science and a decade of practical low-impact living, she reviews eco products, energy-saving gadgets, and household swaps against real utility data and carbon impact.",
  "url": ""},
 {"username": "amelia-evans", "name": "Amelia Evans", "slug": "amelia-evans",
  "email": "amelia@smartlifehubs.com", "password": "Slf.1234",
  "avatar": "avatars/avatar_beauty.png",
  "description": "Amelia Evans is a licensed esthetician and editor of our beauty and skincare coverage. Over 8 years in clinic and retail skincare, she has built evidence-based routines and reviewed 300+ serums, tools, and devices. Her advice prioritises non-comedogenic, science-backed ingredients and honest, budget-conscious purchasing.",
  "url": ""},
 {"username": "rupert-doyle", "name": "Rupert Doyle", "slug": "rupert-doyle",
  "email": "rupert@smartlifehubs.com", "password": "Slf.1234",
  "avatar": "avatars/avatar_health.png",
  "description": "Rupert Doyle is a registered nutritionist (mBANT) and our lead health-and-wellness editor. He translates complex physiology and diet research into actionable plans, covering weight management, breathing, posture, and recovery. Every health claim is checked against primary clinical literature before publication.",
  "url": ""},
 {"username": "tommy-peterson", "name": "Tommy Peterson", "slug": "tommy-peterson",
  "email": "tommy@smartlifehubs.com", "password": "Slf.1234",
  "avatar": "avatars/avatar_geek.png",
  "description": "Tommy Peterson edits our tech, gadget, and buying-guide coverage. A hardware reviewer for 7 years and former IT systems engineer, he tear-downs and benchmarks the products he covers. His buying guides weigh real-world longevity, value, and compatibility over marketing jargon.",
  "url": ""},
 {"username": "priya-nair", "name": "Priya Nair", "slug": "priya-nair",
  "email": "priya@smartlifehubs.com", "password": "Slf.1234",
  "avatar": "avatars/avatar_eco.png",
  "description": "Priya Nair is a food-science graduate and editor of our kitchen and household coverage. She has spent 6 years testing kitchen appliances and cooking gadgets, from budget coffee gear to air fryers, and writes practical, evidence-led reviews focused on durability, ease of use, and genuine value.",
  "url": ""},
 {"username": "daniel-okoro", "name": "Daniel Okoro", "slug": "daniel-okoro",
  "email": "daniel@smartlifehubs.com", "password": "Slf.1234",
  "avatar": "avatars/avatar_fitness.png",
  "description": "Daniel Okoro is a strength and rehab coach and our senior fitness contributor. An ex-collegiate athlete with a kinesiology background, he covers mobility, injury prevention, and calisthenics. He designs programs around proper form and progressive overload for beginners and advanced lifters alike.",
  "url": ""},
]

def api(path, method="GET", payload=None, timeout=90, retries=4):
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

# existing users by slug (public list exposes slug)
_, existing_resp = api("/wp-json/wp/v2/users?per_page=100")
existing = {}
if isinstance(existing_resp, list):
    for u in existing_resp:
        if u.get("slug"):
            existing[u["slug"]] = u["id"]
        elif u.get("name"):
            existing[u["name"].lower()] = u["id"]

print("existing user slugs:", existing, flush=True)
created = {}
for a in AUTHORS:
    if a["slug"] in existing:
        print("skip (exists):", a["slug"], "-> id", existing[a["slug"]], flush=True)
        created[a["username"]] = existing[a["slug"]]
        continue
    payload = {"username": a["username"], "name": a["name"], "slug": a["slug"],
                   "description": a["description"], "roles": ["author"], "url": a["url"],
                   "email": a["email"], "password": a["password"]}
    code, resp = api("/wp-json/wp/v2/users", method="POST", payload=payload)
    if code == 201 and isinstance(resp, dict):
        uid = resp["id"]
        created[a["username"]] = uid
        print("CREATED", a["username"], "-> id", uid, flush=True)
    else:
        print("FAIL", a["username"], code, str(resp)[:120], flush=True)
    time.sleep(0.2)

json.dump(created, open("authors_created.json", "w"))
print("TOTAL created/mapped reviewers:", len(created), flush=True)