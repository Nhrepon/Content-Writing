#!/usr/bin/env python3
"""Rebalance ALL posts (published + future) across 16 author personas.

Keyword-first (title match) routes niche content out of Tommy Peterson's pool to
the 8 new niche authors; existing category map handles the rest. Only PUTs when
the author actually changes. Run in background.

Usage: python rebalance_authors.py
"""
import base64, json, os, re, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(os.path.dirname(HERE), "wp.json"), encoding="utf-8"))[0]
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

AUTHORS = {"james-mitchell": 4, "kwame-lawson": 5, "sarah-reid": 6, "amelia-evans": 7,
           "rupert-doyle": 8, "tommy-peterson": 9, "priya-nair": 10, "daniel-okoro": 11,
           "maya-lindstrom": 12, "lucas-bennett": 13, "hannah-brooks": 14,
           "elena-rodriguez": 15, "marcus-webb": 16, "olivia-grant": 17,
           "david-kim": 18, "tobias-werner": 19,
           "simon-carter": 20, "julia-fernandez": 21, "aiden-murphy": 22,
           "ethan-reyes": 23, "sofia-marchetti": 24, "grace-okafor": 25,
           "nathan-caldwell": 26, "isla-moreau": 27, "chloe-hart": 28}

# (regex, author) — first match wins. Niche-specific terms before generic ones.
KEYWORDS = [
    (r"baby|toddler|stroller|car seat|breast pump|diaper|high chair|nursery|pack n play|play yard|"
     r"baby gate|baby carrier|pregnancy|baby registry|sterilizer|sound machine|bottle warmer|"
     r"baby formula|baby monitor|bath thermometer|kid|toy|stem|puzzle|board game|trampoline|"
     r"microscope|science kit|coding robot|play kitchen|walkie talkie|nursing|white noise", "hannah-brooks"),
    (r"senior|medical alert|hearing aid|hearing amplifier|hearing device|mobility|walking cane|walker|"
     r"rollator|grab bar|toilet seat|lift chair|blood pressure|glucose|pulse oximeter|pill organizer|"
     r"stair lift|jar opener|large button|bed rail|shower chair|otc hearing|raised toilet", "elena-rodriguez"),
    (r"garden|lawn mower|mower|irrigation|soaker hose|drip irrigation|soil moisture|ph tester|"
     r"greenhouse|raised bed|grow light|hydroponic|aerogarden|pruning|shears|garden kneeler|"
     r"garden hose|seed starting|chainsaw|hedge trimmer|string trimmer|leaf blower", "olivia-grant"),
    (r"dashcam|ev charger|tire inflator|jump starter|obd2|carplay|android auto|car phone|car vacuum|"
     r"car speaker|subwoofer|fm transmitter|radar detector|head unit|snow cover|trunk organizer|"
     r"emergency car kit|car cover|lumbar support|sunshade|seat cushion|trailer hitch|bike rack|"
     r"motorcycle|intercom|roof box|e-bike|electric bike|bike helmet|bike lock|bike light|bike computer|"
     r"cycling|balance bike|kids bike|road bike|mountain bike|hybrid bike|fat tire bike|cargo bike|"
     r"folding bike|bike pump|bike trainer|bike repair|bike cargo|bike mount|scooter|roof rack|"
     r"rooftop cargo|bike short|cycling short|ev portable|electric vehicle|dash ?cams?", "david-kim"),
    (r"gaming|gpu|cpu cooler|ssd|gaming ram|mechanical keyboard|gaming mouse|gaming headset|"
     r"gaming monitor|stream deck|webcam|green screen|ring light|microphone|capture card|controller|"
     r"ps5|xbox|nintendo switch|steam deck|handheld gaming|retro handheld|gaming laptop|gaming pc|"
     r"gaming desk|gaming chair|vr headset|gaming setup|laptop|macbook|mini pc|ultrawide|4k monitor|"
     r"external hard drive|all-in-one|usb hub|docking station|ram", "marcus-webb"),
    (r"drone|camera|3d printer|laser engraver|telescope|vlogging|drawing tablet|stylus|cricut|"
     r"vinyl cutter|heat press|embroidery machine|sewing machine|action camera|photography|"
     r"selfie stick|tripod|gimbal", "tobias-werner"),
    (r"travel|luggage|esim|pocket wifi|travel adapter|backpack|packing cube|travel pillow|neck pillow|"
     r"passport|money belt|hidden wallet|toiletry|tsa|compression socks|travel insurance|carry-on|"
     r"travel tripod|camera backpack|travel journal|travel size", "lucas-bennett"),
    (r"backpacking|hiking|tent|camping|solar charger|hammock|fire starter|bug spray|bear spray|"
     r"sleeping|power station|camp shower|camping fan|instant tent|truck bed tent|beach|cooler|"
     r"water bottle|binoculars|compass|emergency radio|first aid|picnic|dry bag|sand free|"
     r"beach umbrella|hiking socks|hiking boots|knife|trekking pole|camp stove|stove|solar-powered|"
     r"solar panel", "maya-lindstrom"),
    (r"doorbell|security camera|video doorbell|home security|smart lock|alarm system|ring doorbell|"
     r"nest doorbell|motion sensor", "kwame-lawson"),
    (r"weight loss|lose weight|losing weight|belly fat|fat loss|calories|calorie|metabolism|"
     r"meal prep|water weight|visceral fat|diet|10 pounds|lose 10|steps a day|10000 steps|"
     r"10,000 steps|daily steps|pedometer|creatine|protein powder|nutrition label|water flosser|"
     r"toothbrush|floss", "rupert-doyle"),
    (r"dog|cat|pet|kitten|puppy|reptile|hamster|bird cage|aquarium|fish tank|chicken coop|rabbit|"
     r"bearded dragon|parrot|ferret|guinea pig|pet tech|catnip|litter box", "chloe-hart"),
    # wave-2 sub-niche rules (before ethan's budget catch-all)
    (r"smart ?(watch|band|ring|glasses|scale|plug|bulb|doorbell|lock|display|mirror)|smartwatch|"
     r"wearable|fitness tracker|smartphone|tablet|ipad|power bank|wireless charger|usb-c|airtag|"
     r"luggage tracker|phone", "simon-carter"),
    (r"headphone|earbud|speaker|soundbar|noise cancelling|audio|karaoke|turntable|vinyl|hi-fi|"
     r"sound system|bluetooth speaker", "julia-fernandez"),
    (r"gift|christmas|valentine|secret santa|mother.?s day|father.?s day|teacher gift|gift guide", "aiden-murphy"),
    (r"running|jogging|jog|cardio|treadmill|jump rope|rowing machine|marathon|endurance|elliptical|"
     r"stair climber|speed ladder|interval", "sofia-marchetti"),
    (r"coffee|espresso|kettle|tea|pour over|grinder|milk frother|french press|moka|brew|barista|"
     r"cafetiere", "grace-okafor"),
    (r"dumbbell|kettlebell|resistance band|home gym|weight bench|barbell|pull up bar|gym mat|"
     r"foam roller|ab roller|weight set|adjustable weight|power rack|squat stand|dip bar|"
     r"grip strengthener|battle rope|medicine ball|gymnastics ring|sandbag|exercise mat", "nathan-caldwell"),
    (r"air fryer|blender|slow cooker|instant pot|cookware|knife set|cutting board|food processor|"
     r"toaster|microwave|stand mixer|kitchen scale|ice cream maker|waffle|kitchen tech|smart cooking", "isla-moreau"),
    (r"workout|muscle growth|bodyweight|calisthenics|pull-?up|push-?up|plank|core exercise|glute|"
     r"warm-?up|stretching|flexibility|fitness progress|training plan|exercise routine", "daniel-okoro"),
    (r"led mask|sheet mask|skincare device", "amelia-evans"),
    (r"under \$|budget|cheap|value|accessory|accessories|mount|stand|holder|case|screen protector|"
     r"affordable|office chair|desk lamp|desk mat|cable management|foot rest|blue light|"
     r"vertical mouse|small space desk|standing desk|desk setup|monitor arm|laptop stand", "ethan-reyes"),
]

# category_id -> author (existing map + new niche cats)
PRIORITY = [
    (13, "daniel-okoro"), (91, "daniel-okoro"),
    (5, "james-mitchell"), (215, "james-mitchell"),
    (12, "rupert-doyle"), (172, "rupert-doyle"), (214, "rupert-doyle"), (225, "rupert-doyle"),
    (8, "kwame-lawson"), (216, "kwame-lawson"),
    (222, "amelia-evans"), (223, "amelia-evans"), (224, "amelia-evans"),
    (226, "sarah-reid"),
    (227, "priya-nair"), (617, "priya-nair"),
    (618, "isla-moreau"), (619, "grace-okafor"),
    (9, "tommy-peterson"), (219, "simon-carter"), (217, "simon-carter"), (221, "simon-carter"),
    (218, "julia-fernandez"), (228, "aiden-murphy"), (229, "aiden-murphy"),
    (1, "tommy-peterson"),
    (620, "maya-lindstrom"), (615, "maya-lindstrom"),
    (622, "lucas-bennett"),
    (220, "marcus-webb"), (623, "marcus-webb"),
    (621, "david-kim"),
]
DEFAULT = "tommy-peterson"


def api(path, method="GET", payload=None, retries=4):
    body = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(SITE + path, data=body, method=method,
                               headers={"Authorization": AUTH, "User-Agent": "curl/8.9.1",
                                        "Content-Type": "application/json"})
    for i in range(retries):
        try:
            with urllib.request.urlopen(r, timeout=90) as x:
                return x.status, json.loads(x.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < retries - 1:
                time.sleep(6); continue
            return e.code, e.read().decode("utf-8", "replace")[:200]
        except Exception as e:
            if i < retries - 1:
                time.sleep(3); continue
            return 500, str(e)


def fetch(status):
    out, page = [], 1
    while True:
        code, b = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&_fields=id,title,categories,author"
                      f"&status={status}&context=edit")
        if code != 200 or not isinstance(b, list):
            print(f"fetch {status} page {page} FAIL {code}", flush=True); break
        out.extend(b)
        if len(b) < 100:
            break
        page += 1; time.sleep(0.12)
    return out


def pick(title, cats):
    t = (title or "").lower()
    for pat, a in KEYWORDS:
        if re.search(pat, t):
            return AUTHORS[a]
    cs = set(cats or [])
    for cid, a in PRIORITY:
        if cid in cs:
            return AUTHORS[a]
    return AUTHORS[DEFAULT]


def main():
    posts = fetch("publish") + fetch("future")
    print("posts to evaluate:", len(posts), flush=True)
    changed = 0
    for p in posts:
        aid = pick(p.get("title", {}).get("rendered", ""), p.get("categories"))
        if p.get("author") == aid:
            continue
        code, resp = api(f"/wp-json/wp/v2/posts/{p['id']}", method="PUT", payload={"author": aid})
        if code == 200:
            changed += 1
        else:
            print(f"ERR {p['id']} {code} {str(resp)[:80]}", flush=True)
        time.sleep(0.08)
    print("DONE changed=%d of %d" % (changed, len(posts)), flush=True)


if __name__ == "__main__":
    main()
