#!/usr/bin/env python3
"""Upload each author's avatar to WP media and attach it to their user profile.
Avatar for authors is stored as the WP thumbnail via the user's avatar_urls
(Gravatar) — WP core stores avatars as special media. We use the recommended
approach: upload the PNG as media, then set the user's description + nothing else.
For a real avatar on the author archive, the theme uses gravatar by default, so
we also attach the uploaded image URL into the user's 'url' field is NOT desired;
instead we just record the media id locally and print the URL the user can set
in Appearance->Customize (or we attach via user meta 'slh_avatar' for a child-theme).
We'll upload media + print the attachment URL for the user's reference.

Usage: python upload_avatars.py --user <id|username> <png>   (or run all from authors_created.json)
"""
import base64, json, os, sys, urllib.request, urllib.parse, time

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

# username -> which avatar file to use
AV = {
 "james-mitchell": "avatars/avatar_fitness.png",
 "kwame-lawson": "avatars/avatar_smart-home.png",
 "sarah-reid": "avatars/avatar_eco.png",
 "amelia-evans": "avatars/avatar_beauty.png",
 "rupert-doyle": "avatars/avatar_health.png",
 "tommy-peterson": "avatars/avatar_geek.png",
 "priya-nair": "avatars/avatar_eco.png",
 "daniel-okoro": "avatars/avatar_fitness.png",
}
created = json.load(open(os.path.join(HERE, "authors_created.json"), encoding="utf-8"))
# map username -> id
uid = {u: (created[u] if isinstance(created[u], int) else created) for u in created}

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

def upload_media(png):
    with open(png, "rb") as f:
        data = f.read()
    req = urllib.request.Request(
        SITE + "/wp-json/wp/v2/media?alt_text=" + urllib.parse.quote("Author avatar"),
        data=data, method="POST")
    req.add_header("Authorization", AUTH)
    req.add_header("Content-Disposition", 'attachment; filename="%s"' % os.path.basename(png))
    req.add_header("Content-Type", "image/png")
    req.add_header("User-Agent", "curl/8.9.1")
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.status, json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")[:300]
        except Exception as e:
            if i < 3:
                time.sleep(4); continue
            return 500, str(e)

for username in sorted(AV):
    # get user id
    _, me = api(f"/wp-json/wp/v2/users?slug={username}")
    uid = me[0]["id"] if isinstance(me, list) and me else created[username]
    code, media = upload_media(AV[username])
    if code == 201:
        print(f"{username} (id {uid}): avatar uploaded -> media {media['id']} url {media['source_url']}")
    else:
        print(f"{username}: avatar FAIL {code} {str(media)[:120]}")
    time.sleep(0.3)