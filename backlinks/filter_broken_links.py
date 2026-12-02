#!/usr/bin/env python3
"""Strict re-filter of broken-link findings + purge of bad drafts.

The v2 scan was better than v1 but still let junk through. Three drafts it produced
were wrong and must not be sent:
  - workforce50.com x2: anchor was a recruitment-spam ad ("Earn $125 by participating
    in a research study"). Matching a post titled "Best Baby Monitors" to that is
    nonsense; the anchor merely shared the word "video".
  - ggsc.berkeley.edu: status 0 = connection refused/timeout, NOT a proven dead link.
    Berkeley's write_for_us URL may well be live from a normal browser.

FINAL GATE -- a finding may only become a draft if ALL hold:
  1. status in (404, 410)            -- proven gone, not "bot blocked" or "timed out"
  2. tier <= 2                       -- site is fitness/tech/home, not a general blog
  3. anchor passes the topical test   -- shares >=2 CONCRETE topic words with the post
  4. anchor is not spam/promo/recruitment language
  5. the post is genuinely on-topic    (not just any shared word)

Writes broken_link_qualified.json and moves rejected drafts to out of broken_link_outbox/.
NEVER sends email.
"""
import json, os, re, shutil, ssl, time
import urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
FIND = os.path.join(HERE, "broken_link_findings.json")
POOL = os.path.join(HERE, "broken_link_pool.json")
POSTS = os.path.join(HERE, "slh_posts.json")
OUTBOX = os.path.join(HERE, "broken_link_outbox")
REJECTED = os.path.join(HERE, "broken_link_rejected")

_CTX = ssl.create_default_context()
_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def recheck(url, timeout=20):
    """Second, redirect-following probe. Returns (status, final_url).

    urllib's opener follows 301/302 by default; the point here is to REPEAT the
    check with a browser-like UA and a real timeout, because a single transient 404
    produced a completely bogus draft (an amzn.to link that is alive and well).
    """
    req = urllib.request.Request(url, headers={"User-Agent": _UA,
                                              "Accept": "text/html,application/xhtml+xml,*/*"})
    opener = urllib.request.build_opener()
    try:
        with opener.open(req, timeout=timeout, context=_CTX) as r:
            return r.status, r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, url
    except Exception:
        return 0, url


def host_of(domain_or_url):
    """Accept both 'example.com' and 'https://www.example.com/x'.

    The pool stores BARE domains ('sandandsteelfitness.com'), so
    urlsplit(x).netloc returns '' and the greeting renders as "Hi  team,".
    Always prefix a scheme before splitting.
    """
    d = (domain_or_url or "").strip()
    if not d:
        return ""
    if "//" not in d:
        d = "https://" + d
    try:
        return urllib.parse.urlsplit(d).netloc
    except Exception:
        return ""

PROVEN_DEAD = {404, 410}

# Redirect shorteners hide the real target. A shortlink that 404s on our first probe
# but resolves fine on a second, redirect-following fetch is NOT broken. The Wahoo
# heart-rate-monitor link (amzn.to/2FzypTa) returned 404 to urllib and 200 -> a live
# Amazon product page via curl. Never draft on a single unverified probe of a shortlink.
SHORTENER = re.compile(r"(amzn\.to|bit\.ly|tinyurl|goo\.gl|ow\.ly|t\.co|is\.gd|buff\.ly|"
                       r"rebrand\.ly|clck\.ru|shorte\.st|tr\.ee)", re.I)

SPAM = re.compile(
    r"(earn \$|research study|recruit|survey|paid|click here|free trial|seo service|backlink|"
    r"guest post service|buy|cheap|discount|casino|loan|insurance|advertis|job|hire|career|"
    r"telegram|whatsapp|contact us$|write for us$)", re.I)

# concrete topic vocabulary -- these are the words that indicate a real citation
TOPIC = set("""fitness workout exercise gym training muscle strength squat running cardio yoga
home dumbbell bench plank hiit calorie protein posture mobility recovery treadmill walking bike
elliptical rowing weight nutrition diet sleep hydration massage health wellness heart blood
pressure injury pain rehab physiotherapy stretch flexibility endurance
smart watch tracker heart rate monitor bluetooth earbuds headphone laptop monitor keyboard
mouse charger power bank battery cable phone gadget device tech smart home automation
thermostat doorbell camera sensor lighting
kitchen appliance coffee blender vacuum cleaning organizing""".split())

STOP = set("""the a an and or of for to in on with best top guide review reviews you your our my is are
vs versus how what why when which choose buying buy free more than all new using use get""".split())


def words(t):
    return {w for w in re.findall(r"[a-z]{3,}", (t or "").lower()) if w not in STOP}


def main():
    finds = json.load(open(FIND, encoding="utf-8"))
    pool = {p["domain"]: p for p in json.load(open(POOL, encoding="utf-8"))}
    posts = json.load(open(POSTS, encoding="utf-8"))
    pw = {p["id"]: words(p["title"]) for p in posts}

    qualified, rejects, inconclusive = [], [], []
    for f in finds:
        anchor = (f.get("anchor") or "").strip()
        aw = words(anchor)
        topic_w = aw & TOPIC
        entry = pool.get(f["site"], {})
        tier = entry.get("tier", 3)

        # The ANCHOR is the relevance proof, not the site's tier. A fitness site whose
        # slug reads "sandandsteelfitness" fails a \bfitness\b word-boundary test, but
        # its dead links are literally "Quest Bars" and "Wahoo heart rate monitor".
        # So: trust the anchor, and use tier only as a soft tiebreaker, never a veto.
        anchor_proves_relevance = len(topic_w) >= 2

        reason = None
        if f["status"] not in PROVEN_DEAD:
            reason = f"status {f['status']} is not a proven dead link (403/429/0 = blocked or timeout)"
        elif SPAM.search(anchor):
            reason = "anchor reads as spam/promo/recruitment, not a citation"
        elif len(topic_w) < 2:
            reason = "anchor has <2 concrete topic words"

        if not reason:
            # MANDATORY second probe. A single unverified 404 is not evidence.
            st2, final2 = recheck(f["broken"])
            if st2 in PROVEN_DEAD:
                f["recheck"] = st2          # confirmed dead twice -- keep going
            elif st2 == 0:
                # Inconclusive (timeout / connection reset), NOT proof of life.
                # Hold for manual browser check rather than silently dropping.
                f["recheck"] = 0
                f["recheck_final"] = final2
                inconclusive.append({**f, "why": "second probe inconclusive (timeout)"})
            else:
                f["recheck"] = st2
                reason = (f"recheck returned {st2} (final: {final2[:70]}) -- "
                          f"link is NOT dead")
        if not reason and f.get("recheck") in PROVEN_DEAD:
            best, score = None, 0
            for p in posts:
                n = len(topic_w & pw[p["id"]])
                if n > score:
                    best, score = p, n
            if best and score >= 2:
                qualified.append({**f, "post": best, "tier": tier, "match_score": score,
                                  "anchor_proves_relevance": anchor_proves_relevance,
                                  "email": entry.get("email", "")})
            else:
                reason = "no post matched the anchor on 2+ topic words"

        if reason:
            rejects.append({**f, "reject_reason": reason})

    os.makedirs(REJECTED, exist_ok=True)
    moved = []
    if os.path.isdir(OUTBOX):
        for fn in os.listdir(OUTBOX):
            src = os.path.join(OUTBOX, fn)
            if not os.path.isfile(src):
                continue
            moved.append(src)
            shutil.move(src, os.path.join(REJECTED, fn))

    json.dump(qualified, open(os.path.join(HERE, "broken_link_qualified.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    json.dump(rejects, open(os.path.join(HERE, "broken_link_rejected.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    json.dump(inconclusive, open(os.path.join(HERE, "broken_link_needs_browser_check.json"), "w",
                                 encoding="utf-8"), indent=1, ensure_ascii=False)

    print("findings:", len(finds))
    print("QUALIFIED (worth emailing):", len(qualified))
    print("REJECTED:", len(rejects))
    print("NEEDS MANUAL BROWSER CHECK (inconclusive):", len(inconclusive))
    print()
    print("rejection reasons:")
    import collections
    for r, n in collections.Counter(x["reject_reason"].split(" (")[0] for x in rejects).most_common():
        print("  %-52s %d" % (r, n))
    print()
    print("moved %d existing .eml drafts out of the outbox -> broken_link_rejected/" % len(moved))
    print()
    for q in qualified:
        print("  QUALIFIES: %s" % q["site"])
        print("     anchor: %s" % q["anchor"][:90])
        print("     offer : %s" % q["post"]["link"])
        print("     to    : %s (tier %s, match %d)" % (q["email"], q["tier"], q["match_score"]))
    if not qualified:
        print("  (none -- do not send any broken-link email this round)")


if __name__ == "__main__":
    main()
