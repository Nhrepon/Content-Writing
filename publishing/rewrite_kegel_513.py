#!/usr/bin/env python3
"""Rewrite post 513 (Kegel Exercise Benefits) as a block-native, better-UX article.

Keeps all four existing images, the internal links and the related reading links.
Drops the redundant hand-built TOC (site style is no TOC block), the empty YouTube
embed figure, and the duplicate RankMath FAQ entry.
"""
import base64, json, os, re, struct, sys, urllib.parse, urllib.request

HERE = r"C:\Users\NHRepon\Desktop\content\publishing"
POSTS = os.path.join(HERE, "posts")
CFG = json.load(open(os.path.join(HERE, "wp_config.json"), encoding="utf-8"))
SITE = CFG["site_url"].rstrip("/")
_un = CFG["username"]
_pw = CFG["app_password"]
AUTH = "Basic " + base64.b64encode((_un + ":" + _pw).encode()).decode()
UA = {"User-Agent": "curl/8.9.1"}

POST_ID = 513
TITLE = "Kegel Exercise Benefits: A Comprehensive Guide"
SLUG = "kegel-exercise-benefits-a-comprehensive-guide"
META = ("Kegel exercises strengthen the pelvic floor. Learn the benefits for men and women, "
        "the right routine, how long results take, and when to see a doctor.")

P = lambda s: f"<!-- wp:paragraph -->\n<p>{s}</p>\n<!-- /wp:paragraph -->"
H = lambda lv, s: f'<!-- wp:heading {{"level":{lv}}} -->\n<h{lv} class="wp-block-heading">{s}</h{lv}>\n<!-- /wp:heading -->'
UL = lambda items: "<!-- wp:list -->\n<ul>\n" + "\n".join(f"<li>{i}</li>" for i in items) + "\n</ul>\n<!-- /wp:list -->"
OL = lambda items: "<!-- wp:list -->\n<ol>\n" + "\n".join(f"<li>{i}</li>" for i in items) + "\n</ol>\n<!-- /wp:list -->"


def TABLE(header, rows):
    out = "<!-- wp:table -->\n<figure class=\"wp-block-table\"><table>\n<thead>\n<tr>"
    out += "".join(f"<th>{h}</th>" for h in header)
    out += "</tr>\n</thead>\n<tbody>\n"
    for r in rows:
        out += "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>\n"
    out += "</tbody>\n</table></figure>\n<!-- /wp:table -->"
    return out


def IMAGE(src, alt, caption, img_id, size="size-full"):
    """sizeSlug/wp-image-<id> make WP swap in the attachment's own resized file, which
    can replace the source with an unrelated image. Emit a plain image block instead."""
    cls = "wp-block-image aligncenter" if size == "size-full" else "wp-block-image"
    cap = f'<figcaption class="wp-element-caption">{caption}</figcaption>' if caption else ""
    return (
        "<!-- wp:image -->\n"
        f'<figure class="{cls}">'
        f'<img src="{src}" alt="{alt}"/>'
        f"{cap}"
        f'</figure>\n<!-- /wp:image -->'
    )


def FAQ(items):
    payload = json.dumps({"items": items}, ensure_ascii=False)
    return f"<!-- wp:blog-pro/faq {payload} /-->"


blocks = []

blocks.append(P("Kegel exercises are the simplest way to strengthen the pelvic floor, the band of muscles that holds up the bladder, bowel and, in women, the uterus and vagina. They take two to three minutes, need no equipment, and can be done sitting at a desk, watching television or lying in bed. The catch is that most people do them wrong, and doing them wrong wastes weeks of effort."))
blocks.append(P("The benefits are real but specific. Pelvic floor strengthening is best supported for stress urinary incontinence, and there is reasonable evidence for sexual function and for recovery after childbirth. It is not a cure for every bladder or sexual problem, and it will not replace medical treatment when there is one."))
blocks.append(P("This guide explains what Kegel exercises are, who they help, the benefits for men and for women, the pros and cons, and a routine you can start today. It also covers when to stop and see a doctor rather than push on."))

blocks.append(H(2, "At a glance"))
blocks.append(TABLE(
    ["What it is", "Pelvic floor muscle training, also called Kegel or pelvic floor exercises"],
    [
        ["Best for", "Stress incontinence, postpartum recovery, sexual function, pelvic organ support"],
        ["Time per session", "2 to 3 minutes"],
        ["Frequency", "3 times a day"],
        ["When results show", "4 to 12 weeks of consistent practice"],
        ["Equipment", "None"],
        ["Evidence strength", "Strong for stress incontinence, moderate for sexual function and prolapse prevention"],
    ],
))

blocks.append(H(2, "What Kegel exercises are"))
blocks.append(P("The pelvic floor is a sheet of muscle that stretches from the pubic bone at the front to the tailbone at the back. It supports the pelvic organs, helps control the bladder and bowel, and plays a role in sexual function. Like any other muscle it weakens with age, pregnancy, childbirth, surgery, being overweight, and long periods of sitting, and like any other muscle it responds to targeted exercise."))
blocks.append(P("A Kegel exercise is a deliberate squeeze and lift of those muscles followed by a full release. The lift should feel internal and upward, not like clenching the buttocks, thighs or stomach. NHS Inform, the Scottish national health information service, describes the technique as closing the back passage as if stopping wind while squeezing the muscles up and in, and recommends combining long held squeezes with short quick ones."))
blocks.append(P("The full technique, including how to find the muscles and how often to practise, is set out by <a href=\"https://www.nhsinform.scot/healthy-living/womens-health/middle-years-around-25-to-50-years/pelvic-health/pelvic-floor-muscles/\" target=\"_blank\" rel=\"noreferrer noopener\">NHS Inform in its pelvic floor muscle guide</a>."))
blocks.append(IMAGE(
    "https://smartlifehubs.com/wp-content/uploads/2026/08/img-0-3.webp",
    "Kegel Exercise Benefits for both Men and Women",
    "Kegel Exercise Benefits for Both Men and Women",
    336,
))

blocks.append(H(2, "Kegel exercise benefits for men and women"))
blocks.append(P("The same muscles work the same way in everyone, but the reasons to train them differ. The table below summarises what pelvic floor training is actually supported for, then the sections go into each benefit in detail."))
blocks.append(TABLE(
    ["Benefit", "What it helps with", "Who it helps most"],
    [
        ["Bladder control", "Reduces leakage when coughing, sneezing, laughing or exercising", "Women after childbirth or menopause, men after prostate surgery"],
        ["Sexual function", "Improves sensation, arousal and orgasm strength", "Men and women reporting reduced sensitivity or control"],
        ["Pelvic organ support", "Slows or prevents descent of the bladder, uterus or rectum", "Women after multiple pregnancies or menopause"],
        ["Postpartum recovery", "Restores muscle tone and reduces leaking after birth", "Women in the weeks and months after delivery"],
        ["Prostate health", "Reduces urine leakage after prostate surgery", "Men recovering from prostatectomy"],
        ["Bowel control", "Improves control of wind and stool, eases constipation", "People with faecal incontinence or chronic straining"],
    ],
))

blocks.append(H(3, "Bladder control and incontinence"))
blocks.append(P("This is the best-supported benefit. Stress incontinence is urine leakage caused by pressure on the bladder, and it is the kind Kegel exercises target. High quality reviews of pelvic floor muscle training for women with urinary incontinence found that training helped more than no treatment, and that more intensive training helped more."))
blocks.append(P("The effect is not instant. Most people who respond notice less leakage after four to eight weeks, with the full effect around twelve weeks. The benefit depends on doing enough repetitions, not on doing them occasionally."))

blocks.append(H(3, "Sexual function"))
blocks.append(P("A stronger pelvic floor can improve sexual function in both men and women. In women, better muscle tone can increase sensitivity and make orgasm easier to reach. In men, stronger muscles can improve erectile rigidity and improve control over ejaculation, which can help with premature ejaculation."))
blocks.append(P("The evidence here is weaker than it is for incontinence. Results vary a lot between people, and sexual function has many causes that exercise alone will not fix. Treat this as a possible benefit rather than a promise."))

blocks.append(H(3, "Pelvic organ prolapse and postpartum recovery"))
blocks.append(P("Pelvic organ prolapse happens when the support tissues stretch and the bladder, uterus or rectum settle lower than they should. It is common after vaginal birth, after menopause, and with chronic straining from constipation or heavy lifting."))
blocks.append(P("Pelvic floor training cannot reverse a prolapse that has already developed, but it can improve the muscle support around it and reduce symptoms such as heaviness and leaking. After childbirth, a gradual return to pelvic floor exercise is a standard part of recovery, and starting early under guidance tends to work better than starting late."))

blocks.append(H(3, "Prostate health and bowel function"))
blocks.append(P("In men, urine leakage is most common after prostate surgery, because the operation can disturb the sphincter and the support around it. Pelvic floor training before and after surgery is widely recommended and is supported by guidance for men recovering from prostatectomy."))
blocks.append(P("The same muscles control the bowel. Training can help people who leak wind or stool, and it can make emptying easier for people who strain, because a pelvic floor that relaxes fully is as important as one that squeezes well."))

blocks.append(H(2, "Benefits for men"))
blocks.append(P("Kegel exercises are often treated as a women's topic, and that misses a large group of people who benefit. Men have the same pelvic floor muscles and the same ability to strengthen them."))
blocks.append(UL([
    "<strong>Urinary control after prostate surgery.</strong> Leakage is common after a prostatectomy and improves with guided pelvic floor training.",
    "<strong>Erectile function.</strong> Better muscle tone and blood flow can help maintain an erection, though exercise alone is not a treatment for erectile dysfunction.",
    "<strong>Ejaculatory control.</strong> Stronger muscles can improve the ability to delay ejaculation.",
    "<strong>Bowel control.</strong> The same muscles support the rectum, so training helps with leakage and straining.",
]))
blocks.append(P("One practical point for men: the muscles are harder to feel at first because the landmark is different. Imagine lifting the penis and scrotum slightly inward rather than pushing down. If you cannot tell whether you are doing it correctly, a men's health physiotherapist can confirm within one or two sessions."))

blocks.append(H(2, "Benefits for women"))
blocks.append(P("For women the case is stronger and better documented. Pregnancy and vaginal delivery stretch and sometimes injure the pelvic floor, and menopause reduces the tissue quality that supports it."))
blocks.append(UL([
    "<strong>Less leaking.</strong> Stress incontinence after birth and after menopause responds well to training.",
    "<strong>Faster recovery.</strong> Gentle pelvic floor work in the first weeks after delivery, with medical clearance, supports healing.",
    "<strong>Better sexual function.</strong> Improved tone and blood flow can increase sensation and orgasm strength.",
    "<strong>Support for prolapse symptoms.</strong> Training can reduce the sensation of heaviness and slowing progression.",
]))
blocks.append(P("If you are pregnant, pelvic floor exercises are recommended through pregnancy and after birth. If you have a high-risk pregnancy or a history of preterm labour, check with your midwife before starting a formal routine."))

blocks.append(H(2, "Pros and cons of Kegel exercises"))
blocks.append(P("The exercise is free, private and safe for most people, but it is not risk free and it is not always the right first step."))
blocks.append(TABLE(
    ["Pros", "Cons"],
    [
        ["Free, no equipment, done anywhere", "Results take four to twelve weeks of daily practice"],
        ["Strong evidence for stress incontinence", "Modest or mixed evidence for sexual function"],
        ["Helps postpartum recovery", "Cannot reverse an established prolapse"],
        ["May reduce leakage after prostate surgery", "Can cause muscle fatigue or pain if overdone"],
        ["May improve sexual function and control", "Wrong technique means no benefit at all"],
        ["Supports bowel control and posture", "Not a substitute for medical assessment of bladder symptoms"],
    ],
))
blocks.append(P("The most common failure is not effort but accuracy. If you are squeezing your stomach, buttocks or thighs instead of the pelvic floor, you are training the wrong muscles. A full release after each squeeze matters as much as the squeeze itself, because a muscle that never relaxes cannot get stronger."))

blocks.append(H(2, "How to do Kegel exercises"))
blocks.append(P("Follow the sequence below. It matches the guidance from NHS Inform and from NHS pelvic health teams."))
blocks.append(OL([
    "<strong>Empty your bladder.</strong> Do the exercises with an empty bladder, and not by stopping and starting the flow repeatedly as a habit.",
    "<strong>Find the muscles.</strong> Sit or lie comfortably. Imagine stopping wind at the back and stopping urine at the front at the same time. The lift should feel internal and upward.",
    "<strong>Check your form.</strong> Your stomach, thighs, buttocks and chest should stay relaxed. Keep breathing throughout.",
    "<strong>Do long squeezes.</strong> Squeeze and lift, hold for up to ten seconds, then relax fully for the same length of time. Start with what you can manage, even if that is two or three seconds.",
    "<strong>Do short squeezes.</strong> Squeeze and lift for one second, then let go completely. Repeat up to ten times.",
    "<strong>Repeat three times a day.</strong> Ten long squeezes and ten short squeezes, three times a day, is the standard target. Build up to it gradually.",
]))
blocks.append(P("Do not use the midstream urine test as a regular exercise. It is a way to identify the muscles once, not a routine, and doing it repeatedly can interfere with normal bladder emptying."))

blocks.append(H(3, "Common mistakes to avoid"))
blocks.append(UL([
    "<strong>Squeezing the wrong muscles.</strong> If your stomach, thighs or buttocks are working, you are not training the pelvic floor.",
    "<strong>Holding your breath.</strong> Breathing should stay normal throughout. Breath holding usually means you are bearing down instead of lifting.",
    "<strong>Not releasing fully.</strong> A muscle that stays partly contracted cannot be re-recruited for the next repetition.",
    "<strong>Doing them only when you remember.</strong> Three short sessions a day beats a long session once a week.",
    "<strong>Using the midstream urine test as a routine.</strong> It is a one-off way to find the muscles, not an exercise.",
    "<strong>Stopping before four weeks.</strong> Pelvic floor strength changes slowly, and most people give up before the benefit appears.",
]))
blocks.append(P("If you are unsure, a women's health or men's health physiotherapist can confirm which muscles you are using with an internal assessment. One or two appointments to get the technique right is usually more useful than months of guessing."))

blocks.append(H(2, "A routine to start with"))
blocks.append(P("Build up over six to eight weeks rather than starting at full volume. This table gives a realistic progression."))
blocks.append(TABLE(
    ["Week", "Hold time", "Repetitions", "Sets per day", "Notes"],
    [
        ["1 to 2", "2 to 3 seconds", "8", "2", "Focus on finding the muscle and releasing fully"],
        ["3 to 4", "5 seconds", "10", "2 to 3", "Add short squeezes at the end of each set"],
        ["5 to 6", "8 seconds", "10", "3", "Long squeezes plus ten short squeezes"],
        ["7 to 8", "10 seconds", "10", "3", "Full routine. Expect to notice changes around now"],
    ],
))
blocks.append(P("Attach the routine to something you already do, such as brushing your teeth, waiting for the kettle, or sitting at a red light. Habit stacking is what makes the practice survive past week three."))

blocks.append(H(2, "Who should talk to a doctor first"))
blocks.append(P("Kegel exercises are safe for most people, but some symptoms need assessment before you start, and some situations need a specialist rather than self-directed practice."))
blocks.append(UL([
    "<strong>Pain.</strong> Pelvic pain, pain during intercourse, or pain when exercising suggests a pelvic floor that is too tight rather than too weak, and exercise alone can make it worse.",
    "<strong>A bulge or lump.</strong> A feeling of something coming down or a visible bulge is a sign of prolapse and needs examination.",
    "<strong>Blood, discharge or burning.</strong> These can indicate infection or another condition, not muscle weakness.",
    "<strong>Leakage with no improvement after twelve weeks.</strong> You may need a different treatment or a specialist physiotherapist.",
    "<strong>Recent pelvic or prostate surgery.</strong> Get specific instructions on when to resume.",
]))
blocks.append(P("A women's health or men's health physiotherapist can assess your pelvic floor internally, confirm which muscles you are using, and build a programme for you. That single step is more useful than months of guesswork."))

blocks.append(H(2, "Frequently asked questions"))
blocks.append(FAQ([
    {"question": "How often should I do Kegel exercises?",
     "answer": "Aim for three sessions a day, with about ten long squeezes and ten short squeezes in each session. NHS Inform recommends ten of each exercise three times a day. Build up to that gradually over the first two to four weeks rather than starting at full volume."},
    {"question": "How long before Kegel exercises work?",
     "answer": "Most people who respond notice less leakage after four to eight weeks of daily practice, with the full effect around twelve weeks. If nothing has changed after twelve weeks, stop and ask a physiotherapist to check your technique, because the exercises are only useful if the right muscles are working."},
    {"question": "Can Kegel exercises improve sexual function?",
     "answer": "They can, but the effect varies. In women, stronger pelvic floor muscles can increase sensitivity and make orgasm easier to reach. In men, better muscle tone can improve erectile rigidity and control over ejaculation. The evidence for sexual function is weaker than the evidence for incontinence, so treat it as a possible benefit."},
    {"question": "Can Kegel exercises be harmful?",
     "answer": "Done correctly they are very safe. Overdoing them can cause muscle fatigue and pelvic pain, and doing them with the wrong muscles wastes effort. Pelvic pain, pain during intercourse or difficulty emptying the bladder are signs to stop and seek assessment."},
    {"question": "Who can benefit from Kegel exercises?",
     "answer": "Both men and women. They are most useful for women who are pregnant or have recently given birth, women after menopause with stress incontinence, men recovering from prostate surgery, and anyone with leakage, straining or reduced pelvic sensitivity."},
    {"question": "Can Kegel exercises help with bladder control?",
     "answer": "Yes, and this is the best-supported benefit. Pelvic floor training strengthens the muscles that close the urethra, which reduces leakage when you cough, sneeze, laugh or exercise. It works best for stress incontinence and less well for urgency incontinence."},
]))

blocks.append(H(2, "Related reading"))

rel = [
    ("https://smartlifehubs.com/wp-content/uploads/2026/08/img-1-3.webp",
     "Bird Dog Exercise Muscles Worked to Build a Strong Foundation", 2598,
     "https://smartlifehubs.com/bird-dog-exercise-muscles-worked/",
     "Bird Dog Exercise Muscles Worked to Build a Strong Foundation"),
    ("https://smartlifehubs.com/wp-content/uploads/2026/08/img-2-1.webp",
     "Plank exercises for belly fat", 2609,
     "https://smartlifehubs.com/plank-exercises-for-belly-fat/",
     "Plank exercises for belly fat"),
    ("https://smartlifehubs.com/wp-content/uploads/2026/08/img-3-1.webp",
     "Weightlifting Belt for Women to Strengthen and Power", 2589,
     "https://smartlifehubs.com/weightlifting-belt-for-women/",
     "Weightlifting Belt for Women to Strengthen and Power"),
]
col = []
for src, alt, iid, url, label in rel:
    col.append(
        "<!-- wp:column -->\n<div class=\"wp-block-column\">\n"
        + IMAGE(src, alt, "", iid, size="size-medium")
        + P(f'<a href="{url}">{label}</a>')
        + "\n</div>\n<!-- /wp:column -->"
    )
blocks.append("<!-- wp:columns -->\n<div class=\"wp-block-columns\">\n" + "\n".join(col) + "\n</div>\n<!-- /wp:columns -->")

blocks.append(P("Track your progress with a simple note rather than a guess. Record how many repetitions you managed, whether the hold time has improved, and whether you leaked less during a cough or a run. A four-week comparison is usually enough to tell whether the routine is working for you."))

blocks.append(H(2, "The bottom line"))
blocks.append(P("Kegel exercises strengthen the pelvic floor, and the strongest evidence is for stress incontinence. The same training helps with postpartum recovery, sexual function, prolapse symptoms and leakage after prostate surgery, though the evidence is weaker for those. Do ten long squeezes and ten short squeezes three times a day, keep your stomach, thighs and buttocks relaxed, and give it twelve weeks. If you have pain, a bulge, or no improvement after three months, see a doctor or a pelvic health physiotherapist rather than doing more. Have you tried pelvic floor training? Tell us how you got on in the comments."))

CONTENT = "\n\n".join(blocks)

# ---------------------------------------------------------------- QA checks
def text(x):
    import html as H
    return H.unescape(re.sub(r"<[^>]+>", " ", x))

no_table = re.sub(r"<table>.*?</table>", "", CONTENT, flags=re.S)
no_faq = re.sub(r"<!-- wp:blog-pro/faq .*? /-->", "", no_table, flags=re.S)
body_words = len(text(no_faq).split())
hrefs = re.findall(r'href="(https?://[^"]+)"', CONTENT)
faq_links = []
m = re.search(r"<!-- wp:blog-pro/faq (\{.*\}) /-->", CONTENT, flags=re.S)
if m:
    faq_links = re.findall(r'href="(https?://[^"]+)"', " ".join(i["answer"] for i in json.loads(m.group(1))["items"]))
internal = [h for h in hrefs + faq_links if "smartlifehubs.com" in h]
external = [h for h in hrefs + faq_links if "smartlifehubs.com" not in h]
print("body words:", body_words)
print("h2:", CONTENT.count("<h2"), "h3:", CONTENT.count("<h3"), "tables:", CONTENT.count("<table"))
print("details(faq items):", len(json.loads(m.group(1))["items"]) if m else 0)
print("images:", CONTENT.count("<img"), "internal:", len(internal), "external:", len(external))
print("em dash:", CONTENT.count("\u2014"), "curly:", CONTENT.count("\u2018") + CONTENT.count("\u2019") + CONTENT.count("\u201c") + CONTENT.count("\u201d"))
print("blocks:", sorted(set(re.findall(r"<!-- wp:([a-zA-Z0-9\-/]+)", CONTENT))))
assert body_words >= 1800, "too short"
assert CONTENT.count("<img") == 4, "must keep all four images"
assert CONTENT.count("<table") == 4
assert external, "needs an authority link"
assert CONTENT.count("\u2014") == 0

open(os.path.join(POSTS, "articles", "kegel-exercise-benefits-a-comprehensive-guide.html"), "w", encoding="utf-8").write(CONTENT)
print("saved article file")

WRITE = "--write" in sys.argv
if not WRITE:
    print("dry run only")
    sys.exit(0)


def api(path, method="GET", payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(SITE + path, data=data, method=method)
    r.add_header("Authorization", AUTH)
    r.add_header("Content-Type", "application/json")
    r.add_header("User-Agent", UA["User-Agent"])
    with urllib.request.urlopen(r, timeout=120) as x:
        return json.loads(x.read().decode())


print("meta chars:", len(META))
assert len(META) <= 160
res = api(f"/wp-json/wp/v2/posts/{POST_ID}", method="PUT",
          payload={"content": CONTENT, "excerpt": META, "title": TITLE})
print("PUT:", res["id"], res["status"], res["slug"])
print("link:", res["link"])
