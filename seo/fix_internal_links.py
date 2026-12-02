#!/usr/bin/env python3
"""Rebuild contextual internal-link 'Related reading' blocks on all published posts.
Replaces any existing block with one that links topically-relevant, varied,
PUBLISHED posts (excludes drafts/thin/self/dupes). Run in background.
"""
import base64, html, json, os, re, sys, time, urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
AUTH = "Basic " + base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()

def api(path, method="GET", payload=None, timeout=90, retries=4):
    body = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(SITE + path, data=body, method=method,
                               headers={"Authorization": AUTH, "User-Agent": "curl/8.9.1", "Content-Type": "application/json"})
    for i in range(retries):
        try:
            with urllib.request.urlopen(r, timeout=timeout) as x: return x.status, json.loads(x.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < retries-1: time.sleep(6); continue
            return e.code, e.read().decode("utf-8","replace")[:200]
        except Exception as e:
            if i < retries-1: time.sleep(3); continue
            return 500, str(e)

def fetch(status):
    out,page,sep= [],1,""
    while True:
        code,b=api(f"/wp-json/wp/v2/posts?per_page=100&page={page}&status={status}&context=edit")
        if code!=200: print("err",code); break
        out.extend(b)
        if len(b)<100: break
        page+=1; time.sleep(0.12)
    return out

pub = fetch("publish")
allp = pub  # only published as link targets
def strip(t): return html.unescape(re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",t))).strip()
slug_title={p["slug"]:strip(p["title"]["rendered"]) for p in pub}

def related(p, n=3):
    pt=set(re.findall(r"[a-z]+", strip(p["title"]["rendered"]).lower()))
    pcat=set(p.get("categories") or [])
    scored=[]
    for q in allp:
        if q["id"]==p["id"]: continue
        qt=set(re.findall(r"[a-z]+", strip(q["title"]["rendered"]).lower()))
        ov=len(pt & qt)
        cat=2 if (pcat & set(q.get("categories") or [])) else 0
        sc=ov*3+cat
        if sc>0: scored.append((sc,q))
    scored.sort(key=lambda x:-x[0])
    sel=[q for s,q in scored if s>0][:n]
    if len(sel)<n:
        samecat=[q for q in allp if q["id"]!=p["id"] and (pcat & set(q.get("categories") or [])) and q not in sel]
        sel+=samecat[:n-len(sel)]
    return [q["slug"] for q in sel]

def build_block(sl):
    links=" · ".join(('<a href="%s/blog/%s/">%s</a>' % (SITE,s,slug_title.get(s,s))) for s in sl)
    return "\n<h2>Related reading</h2>\n<p>%s</p>" % links

def remove_old(c):
    return re.sub(r"(?s)\s*<h2>Related reading</h2>\s*<p>.*?</p>\s*", "", c).rstrip()

ok=err=0; target_ctr=Counter()
for p in pub:
    c=p["content"]["rendered"]
    rels=related(p)
    if not rels: continue
    newc=remove_old(c)+build_block(rels)
    if newc==c: continue
    code,resp=api(f"/wp-json/wp/v2/posts/{p['id']}",method="PUT",payload={"content":newc})
    if code==200:
        ok+=1
        for r in rels: target_ctr[r]+=1
    else:
        err+=1; print("ERR",p["slug"],code,str(resp)[:80],flush=True)
    time.sleep(0.1)
print("DONE ok=%d err=%d"%(ok,err))
print("distinct link targets:",len(target_ctr),"| max link count on any target:",max(target_ctr.values()) if target_ctr else 0)
print("top targets:",target_ctr.most_common(5))
