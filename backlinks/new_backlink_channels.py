#!/usr/bin/env python3
"""New backlink channels beyond outreach/comments/broken-link.

Channels:
  profiles   - high-DA social/profile pages (claim + link to site)
  directories - niche business directories (submit listing)
  forums     - Q&A/community participation with signature link

State: new_channels_state.json  {channel: {domain: status}}
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "new_channels_state.json")

PROFILES = [
  "github.com","gitlab.com","about.me","medium.com","dev.to","hashnode.com",
  "linkedin.com","facebook.com","twitter.com","instagram.com","pinterest.com",
  "reddit.com","quora.com","stackoverflow.com","stackexchange.com","behance.net",
  "dribbble.com","producthunt.com","crunchbase.com","angellist.com","indiehackers.com",
  "tumblr.com","blogger.com","wordpress.com","substack.com","notion.site",
]
DIRECTORIES = [
  "yelp.com","yellowpages.com","bingplaces.com","google.com/business","foursquare.com",
  "hotfrog.com","brownbook.net","cylex.us","manta.com","kompass.com",
  "thomsonlocal.com","yell.com","scoot.co.uk","192.com","tupalo.com",
  "cybo.com","find-us-here.com","lacartes.com","where2go.com","bizcommunity.com",
]
FORUMS = [
  "reddit.com/r/fitness","reddit.com/r/smarthome","reddit.com/r/gadgets",
  "quora.com/topic/Fitness","quora.com/topic/Smart-Home","stackoverflow.com",
  "fitness.stackexchange.com","superuser.com",
]

def load():
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as f: return json.load(f)
    return {"profiles":{}, "directories":{}, "forums":{}}

def save(s):
    with open(STATE,"w",encoding="utf-8") as f: json.dump(s,f,indent=2)

def init():
    s = load()
    for d in PROFILES: s["profiles"].setdefault(d, "todo")
    for d in DIRECTORIES: s["directories"].setdefault(d, "todo")
    for d in FORUMS: s["forums"].setdefault(d, "todo")
    save(s)
    print("initialized")
    status()

def status():
    s = load()
    for ch in ("profiles","directories","forums"):
        v = s.get(ch,{})
        from collections import Counter
        print(ch, dict(Counter(v.values())), "total", len(v))

def mark(channel, domain, state):
    s = load()
    s[channel][domain] = state
    save(s)
    print("marked", channel, domain, state)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv)>1 else "status"
    if cmd == "init": init()
    elif cmd == "status": status()
    elif cmd == "mark":
        mark(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        print("usage: init|status|mark <channel> <domain> <state>")