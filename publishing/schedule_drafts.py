#!/usr/bin/env python3
"""Schedule draft posts to auto-publish gradually (default 3/day).
Excludes known duplicate + near-empty drafts. Uses date_gmt (UTC) so TZ is unambiguous.
Usage: python schedule_drafts.py            # schedule all good drafts
       python schedule_drafts.py --limit 3  # schedule first 3 (dry-ish test)
"""
import base64, json, os, sys, time, urllib.request
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

PER_DAY = 3
HOURS = [6, 12, 18]                     # UTC times per day
START_DAYS_OUT = 1                       # begin tomorrow
EXCLUDE = {200, 220, 225, 228, 379, 380, 398, 489, 435}   # duplicates + near-empty

def api(path, method="GET", payload=None, timeout=90, retries=4):
    body = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(SITE + path, data=body, method=method,
                               headers={"Authorization": AUTH, "User-Agent": "curl/8.9.1",
                                        "Content-Type": "application/json"})
    for i in range(retries):
        try:
            with urllib.request.urlopen(r, timeout=timeout) as x:
                return x.status, json.loads(x.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < retries-1: time.sleep(6); continue
            return e.code, e.read().decode("utf-8","replace")[:200]
        except Exception as e:
            if i < retries-1: time.sleep(3); continue
            return 500, str(e)

def fetch_drafts():
    out, page, = [], 1
    while True:
        code, b = api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&_fields=id,slug,status&status=draft&context=edit")
        if code != 200: print("err", code, str(b)[:80]); break
        out.extend(b)
        if len(b) < 100: break
        page += 1; time.sleep(0.12)
    return [p["id"] for p in out if p["status"] == "draft"]

def schedule(ids):
    # deterministic sort: oldest first
    ids = sorted(ids)
    start = datetime.utcnow() + timedelta(days=START_DAYS_OUT)
    ok = err = 0
    for i, pid in enumerate(ids):
        day = start + timedelta(days=i // PER_DAY)
        hh = HOURS[i % PER_DAY]
        dt = day.replace(hour=hh, minute=0, second=0, microsecond=0)
        # avoid any past time
        if dt <= datetime.utcnow():
            dt += timedelta(hours=12)
        dg = dt.strftime("%Y-%m-%dT%H:%M:%S")
        code, resp = api(f"/wp-json/wp/v2/posts/{pid}", method="PUT",
                         payload={"status": "future", "date_gmt": dg})
        if code == 200:
            ok += 1
            if not sys.stdout.isatty() or i < 5:
                print("scheduled %d -> %s" % (pid, dg), flush=True)
        else:
            err += 1; print("ERR %d %s %s" % (pid, code, str(resp)[:80]), flush=True)
        time.sleep(0.08)
    print("DONE ok=%d err=%d" % (ok, err), flush=True)

if __name__ == "__main__":
    limit = None
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    drafts = [d for d in fetch_drafts() if d not in EXCLUDE]
    print("schedule-ready drafts:", len(drafts), flush=True)
    if limit:
        drafts = drafts[:limit]
        print("TEST: limiting to", len(drafts), flush=True)
    schedule(drafts)
