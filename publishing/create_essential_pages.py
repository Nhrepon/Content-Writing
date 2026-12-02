#!/usr/bin/env python3
"""Create & optimise the essential Smart Life Hubs pages via WP REST API.

Scope: rebuild About + Privacy Policy; create Terms & Conditions, Affiliate
Disclosure, Disclaimer, Cookie Policy. Does NOT touch home/blog/contact.
"""
import json, base64, urllib.request, urllib.parse, os

CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wp_config.json")))
SITE = "https://smartlifehubs.nhrepon.com/"
AUTH = base64.b64encode(f'{CFG["username"]}:{CFG["app_password"]}'.encode()).decode()
MAIL = "nurhossainrepon7248@gmail.com"
EMAIL_LINK = f'<a href="mailto:{MAIL}">{MAIL}</a>'

def fmt(html):
    return html.replace("%%MAIL%%", EMAIL_LINK)

def api(path, method="GET", body=None):
    url = SITE.rstrip("/") + "/wp-json/wp/v2/" + path.lstrip("/")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Basic " + AUTH)
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "curl/8.9.1")
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw else None), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(), dict(e.headers)
    except Exception as e:
        return None, str(e), {}

# ---------------------------------------------------------------------------
# CONTENT  (%%MAIL%% is replaced with the contact email link)
# ---------------------------------------------------------------------------
ABOUT_CONTENT = """<p>Smart Life Hubs is your hands-on guide to the gear that makes everyday life simpler, healthier, and a little more sustainable. We test and review fitness equipment, smart home devices, and eco-friendly products — then turn those findings into honest buying guides you can act on in minutes.</p>

<h2>What we cover</h2>
<p>Every week we publish deep, comparison-first reviews and roundups across three core areas:</p>
<ul>
<li><strong>Fitness gear</strong> — walking pads, treadmills, resistance bands, and equipment that helps you move more from home.</li>
<li><strong>Smart home tech</strong> — lights, plugs, cameras, and automation that make your place safer and easier to manage.</li>
<li><strong>Eco-friendly products</strong> — everyday picks that last longer and tread lighter on the planet.</li>
</ul>

<h2>How we review</h2>
<p>We don&rsquo;t do spec-sheet recitations. Every recommendation is built on the same process:</p>
<ul>
<li><strong>Research first.</strong> We dig into real-world owner reviews, manuals, and technical data before a product earns a spot in a guide.</li>
<li><strong>Test where we can.</strong> Gear makes its way into our own homes and routines, so our verdicts come from experience, not marketing.</li>
<li><strong>Compare, not just recommend.</strong> You&rsquo;ll almost always find a comparison table and a clear &ldquo;bottom line&rdquo; so you can decide fast.</li>
<li><strong>Update regularly.</strong> Prices, specs, and new releases change — we revisit our guides to keep them current.</li>
</ul>

<h2>Our honesty promise</h2>
<p>Smart Life Hubs is reader-supported. Some links on our site are affiliate links, which means we may earn a small commission at no extra cost to you. This never influences our verdicts — we only recommend products we genuinely believe are worth your money. See our full <a href="/affiliate-disclosure/">affiliate disclosure</a> for details.</p>

<h2>Who&rsquo;s behind Smart Life Hubs</h2>
<p>We&rsquo;re a small team of writers and testers who spend far too much time comparing gear. We share one practical goal: helping you buy less, but better. Our guides are written by real people who use this stuff every day — and we only publish recommendations we&rsquo;d happily give a friend.</p>

<h2>Get in touch</h2>
<p>Questions, corrections, or products you&rsquo;d like us to test? We&rsquo;d love to hear from you. Reach out via our <a href="/contact/">contact page</a>.</p>"""

PRIVACY_CONTENT = """<p><em>Last updated: September 2026.</em> This Privacy Policy explains how Smart Life Hubs (&ldquo;we&rdquo;, &ldquo;us&rdquo;, &ldquo;our&rdquo;) collects, uses, and protects your information when you visit https://smartlifehubs.com. By using our site, you agree to the practices described here.</p>

<h2>Who we are</h2>
<p>Smart Life Hubs is a content and review website focused on fitness gear, smart home tech, and eco-friendly products. Our website address is <a href="/">https://smartlifehubs.com</a>. You can reach us at %%MAIL%%.</p>

<h2>Information we collect</h2>
<ul>
<li><strong>Information you give us:</strong> If you contact us, we may receive your name, email address, and the content of your message.</li>
<li><strong>Information collected automatically:</strong> like most websites, we collect technical data such as your browser type, device, IP address, pages visited, and referring URLs through analytics and server logs.</li>
<li><strong>Cookies:</strong> we use cookies and similar technologies to remember preferences and understand how visitors use our content. See our <a href="/cookie-policy/">Cookie Policy</a> for full details.</li>
</ul>

<h2>How we use your information</h2>
<ul>
<li>To operate, maintain, and improve our website and content.</li>
<li>To understand how visitors use the site so we can make it better.</li>
<li>To respond to your questions and requests.</li>
<li>To comply with legal obligations and protect our rights.</li>
</ul>

<h2>Affiliate links &amp; advertising</h2>
<p>Smart Life Hubs participates in affiliate programs, including the Amazon Services LLC Associates Program. When you click an affiliate link and make a purchase, we may earn a commission at no additional cost to you. Some third-party advertising partners may also use cookies to serve more relevant ads. See our <a href="/affiliate-disclosure/">Affiliate Disclosure</a> for full details.</p>

<h2>Third-party services</h2>
<p>We may use trusted third-party providers for analytics, advertising, and email communications. These providers have their own privacy policies that govern your data. We encourage you to review them.</p>

<h2>Your privacy rights (GDPR &amp; CCPA)</h2>
<ul>
<li><strong>Access &amp; correction:</strong> you may request a copy of the personal data we hold about you, or ask us to correct it.</li>
<li><strong>Deletion:</strong> you may ask us to delete your personal data where the law requires.</li>
<li><strong>Opt-out:</strong> you can opt out of non-essential cookies and, where applicable, targeted advertising.</li>
</ul>
<p>To exercise any of these rights, contact us at %%MAIL%%.</p>

<h2>Data retention &amp; security</h2>
<p>We keep personal data only as long as needed for the purposes described here or as required by law. We use reasonable safeguards to protect your information, though no method of transmission over the internet is 100% secure.</p>

<h2>Children&rsquo;s privacy</h2>
<p>Our site is not directed at children under 13, and we do not knowingly collect personal information from them.</p>

<h2>Changes to this policy</h2>
<p>We may update this Privacy Policy from time to time. Changes will be posted on this page with a revised date.</p>

<h2>Contact</h2>
<p>Questions about this policy? Contact us at %%MAIL%%.</p>"""

TERMS_CONTENT = """<p><em>Last updated: September 2026.</em> Welcome to Smart Life Hubs. These Terms &amp; Conditions (&ldquo;Terms&rdquo;) govern your access to and use of https://smartlifehubs.com. By using our website, you agree to be bound by these Terms. If you don&rsquo;t agree, please don&rsquo;t use the site.</p>

<h2>Use of the website</h2>
<p>Smart Life Hubs provides informational content, reviews, and buying guides for fitness gear, smart home tech, and eco-friendly products. You agree to use the site only for lawful, personal purposes and not to interfere with its operation. You may not copy, scrape, or republish our content without written permission.</p>

<h2>Intellectual property</h2>
<p>All content on this site — including text, articles, graphics, logos, and design — is owned by Smart Life Hubs or its content providers and is protected by copyright and other intellectual property laws. You may share brief excerpts with attribution, but commercial use requires our written consent.</p>

<h2>Affiliate links</h2>
<p>Smart Life Hubs is reader-supported. Some links are affiliate links, and we may earn a commission when you buy through them — at no extra cost to you. We only recommend products we genuinely believe in. See our <a href="/affiliate-disclosure/">Affiliate Disclosure</a> for full details.</p>

<h2>Third-party links</h2>
<p>Our site may link to third-party websites. We don&rsquo;t control and aren&rsquo;t responsible for the content, policies, or practices of those sites. Accessing external links is at your own risk.</p>

<h2>Disclaimers</h2>
<p>Our content is for general informational purposes only and reflects our honest opinions at the time of publication. We don&rsquo;t guarantee accuracy, completeness, or fitness for any particular purpose. Product information (prices, specs, availability) may change without notice. See our <a href="/disclaimer/">Disclaimer</a> for details.</p>

<h2>Limitation of liability</h2>
<p>To the fullest extent permitted by law, Smart Life Hubs and its contributors won&rsquo;t be liable for any indirect, incidental, or consequential damages arising from your use of the site or reliance on its content. This includes decisions made based on product reviews or purchasing recommendations.</p>

<h2>Governing law</h2>
<p>These Terms are governed by and construed in accordance with the laws of the jurisdiction in which Smart Life Hubs operates.</p>

<h2>Changes to these Terms</h2>
<p>We may update these Terms from time to time. Changes take effect when posted on this page with a revised date. Your continued use of the site after changes means you accept the updated Terms.</p>

<h2>Contact</h2>
<p>Questions about these Terms? Contact us at %%MAIL%% or via our <a href="/contact/">contact page</a>.</p>"""

AFFILIATE_CONTENT = """<p>Smart Life Hubs is reader-supported. This page explains how we make money and how that affects our content — because we want you to trust every recommendation we publish.</p>

<h2>What are affiliate links?</h2>
<p>Some links on our site are &ldquo;affiliate links.&rdquo; When you click one and make a purchase, we may earn a small commission. This comes from the retailer or marketplace, <strong>not from you</strong> — you never pay more because you used our link.</p>

<h2>Programs we participate in</h2>
<p>Smart Life Hubs is a participant in the Amazon Services LLC Associates Program, an affiliate advertising program designed to provide a means for sites to earn advertising fees by advertising and linking to Amazon.com and affiliated sites. We may also participate in other affiliate programs from retailers we trust.</p>

<h2>Does this affect our reviews?</h2>
<p><strong>No.</strong> Earning a commission never influences what we recommend. Our process is:</p>
<ul>
<li>We research and test products before they appear in a guide.</li>
<li>We base verdicts on performance, value, and fit — not on commission rates.</li>
<li>We&rsquo;re not paid to include a product, and we don&rsquo;t accept payment for positive reviews.</li>
<li>If a product is a genuine winner, we recommend it. If it isn&rsquo;t, we say so.</li>
</ul>

<h2>Our honesty promise</h2>
<p>Transparency is the heart of what we do. Affiliate commissions help keep Smart Life Hubs running and our content free for everyone, but they never buy influence. When a product is linked with an affiliate relationship, we always disclose it clearly.</p>

<h2>Questions</h2>
<p>Want to know more about how we select, test, or receive compensation? We&rsquo;re happy to explain. Contact us at %%MAIL%% or via our <a href="/contact/">contact page</a>.</p>"""

DISCLAIMER_CONTENT = """<p>The content on Smart Life Hubs is provided for general informational purposes only. While we work hard to keep it accurate and helpful, please read the following before relying on anything you read here.</p>

<h2>No professional advice</h2>
<p>Smart Life Hubs publishes product reviews, comparisons, and buying guides for fitness gear, smart home tech, and eco-friendly products. This content is <strong>not</strong> professional, medical, legal, or financial advice. Before making decisions affecting your health, finances, or safety, consult a qualified professional.</p>

<h2>Accuracy &amp; changes</h2>
<p>We aim to keep information accurate and current, but we make no warranties about completeness or reliability. Product specifications, prices, availability, and brand policies change frequently — always confirm details on the retailer or manufacturer&rsquo;s official site before buying.</p>

<h2>Results vary</h2>
<p>Our reviews reflect our experiences and research. Results and satisfaction with any given product will vary depending on your individual use, circumstances, and expectations.</p>

<h2>External links</h2>
<p>Our site links to third-party websites. We don&rsquo;t control their content and aren&rsquo;t responsible for their accuracy, policies, or availability. Visiting external links is at your own discretion.</p>

<h2>Affiliate relationships</h2>
<p>Smart Life Hubs uses affiliate links and may earn a commission when you purchase through them, at no extra cost to you. This helps support our work and never influences our verdicts. See our <a href="/affiliate-disclosure/">Affiliate Disclosure</a> for full details.</p>

<h2>Contact</h2>
<p>Questions or concerns about our content? Contact us at %%MAIL%% or via our <a href="/contact/">contact page</a>.</p>"""

COOKIE_CONTENT = """<p><em>Last updated: September 2026.</em> This Cookie Policy explains how Smart Life Hubs uses cookies and similar technologies when you visit https://smartlifehubs.com.</p>

<h2>What are cookies?</h2>
<p>Cookies are small text files stored on your device when you visit a website. They help sites remember your preferences, understand how visitors use the site, and — in some cases — deliver relevant advertising.</p>

<h2>How we use cookies</h2>
<ul>
<li><strong>Essential cookies:</strong> required for the site to function properly, such as remembering your session and security settings.</li>
<li><strong>Preference cookies:</strong> remember settings like language and display preferences to improve your experience.</li>
<li><strong>Analytics cookies:</strong> help us understand how visitors interact with our content so we can improve it.</li>
<li><strong>Advertising / affiliate cookies:</strong> used by advertising and affiliate partners (including Amazon Associates) to track the effectiveness of links and serve relevant promotions.</li>
</ul>

<h2>Third-party cookies</h2>
<p>Some cookies are set by third-party services we use, such as analytics providers and affiliate networks. These providers have their own privacy policies, and their cookies may be set by their own domains. We encourage you to review those policies.</p>

<h2>Managing cookies</h2>
<p>You can control and/or delete cookies through your browser settings. Most browsers allow you to block or remove cookies, and to set preferences for specific sites. Note that disabling cookies may affect how our site works for you.</p>
<ul>
<li>To manage cookies in your browser, check your browser&rsquo;s help or settings menu.</li>
<li>You can also use browser privacy tools and cookie-management extensions to adjust your preferences.</li>
</ul>

<h2>Consent</h2>
<p>Where required by law, we may ask for your consent before setting non-essential cookies. You can withdraw consent at any time by adjusting your browser settings.</p>

<h2>Contact</h2>
<p>Questions about cookies or this policy? Contact us at %%MAIL%% or via our <a href="/contact/">contact page</a>.</p>"""

# ---------------------------------------------------------------------------
# PAGE DEFINITIONS  (update = existing id; create = new page, guarded by slug)
# ---------------------------------------------------------------------------
EXCERPT = {
    "About Smart Life Hubs": "Smart Life Hubs is your hands-on guide to fitness gear, smart home tech, and eco-friendly products. Learn how we test, review, and recommend — and how we stay honest.",
    "Privacy Policy": "Read how Smart Life Hubs collects, uses, and protects your data — including cookies, analytics, affiliate links, and your rights under GDPR and CCPA.",
    "Terms & Conditions": "These Terms & Conditions govern your use of Smart Life Hubs. Read about permitted use, intellectual property, affiliate links, disclaimers, and liability.",
    "Affiliate Disclosure": "Smart Life Hubs uses affiliate links and may earn a commission at no extra cost to you. See our full disclosure and how we keep recommendations honest.",
    "Disclaimer": "Content on Smart Life Hubs is for informational purposes only. Read our disclaimer on accuracy, product results, and professional advice.",
    "Cookie Policy": "Learn which cookies Smart Life Hubs uses — essential, analytics, advertising, and affiliate — and how to manage or disable them in your browser.",
}

# (action, id-or-None, slug, title, content)
PAGES = [
    ("update", 11, "about", "About Smart Life Hubs", ABOUT_CONTENT),
    ("update", 3, "privacy-policy", "Privacy Policy", PRIVACY_CONTENT),
    ("create", None, "terms-and-conditions", "Terms & Conditions", TERMS_CONTENT),
    ("create", None, "affiliate-disclosure", "Affiliate Disclosure", AFFILIATE_CONTENT),
    ("create", None, "disclaimer", "Disclaimer", DISCLAIMER_CONTENT),
    ("create", None, "cookie-policy", "Cookie Policy", COOKIE_CONTENT),
]

# ---------------------------------------------------------------------------
# EXECUTE
# ---------------------------------------------------------------------------
def slug_exists(slug):
    st, d, _ = api(f"pages?slug={urllib.parse.quote(slug)}&status=publish,draft,pending&context=edit")
    if st == 200 and isinstance(d, list) and d:
        return d[0]
    return None

results = []
for action, pid, slug, title, content in PAGES:
    body = {"title": title, "content": fmt(content), "status": "publish", "excerpt": EXCERPT[title]}
    if action == "update":
        st, resp, _ = api(f"pages/{pid}", "POST", body)
        kind = f"UPDATE id={pid}"
    else:
        existing = slug_exists(slug)
        if existing:
            body["slug"] = slug
            st, resp, _ = api(f"pages/{existing['id']}", "POST", body)
            kind = f"CREATE->UPDATE existing id={existing['id']} slug={slug}"
            pid = existing["id"]
        else:
            body["slug"] = slug
            st, resp, _ = api("pages", "POST", body)
            kind = f"CREATE new slug={slug}"
            pid = resp.get("id") if isinstance(resp, dict) else None
    ok = st in (200, 201)
    slug_recv = (resp.get("slug", "") if isinstance(resp, dict) else "")
    status_recv = (resp.get("status", "") if isinstance(resp, dict) else "")
    results.append((ok, st, pid, slug_recv, status_recv, title))
    print(f"{'OK ' if ok else 'ERR'} {kind:50} http={st} id={pid} status={status_recv} slug={slug_recv!r}")

# Set site tagline/description (SEO)
st, s, _ = api("settings", "POST", {"description": "Smart Life Hubs — honest, hands-on reviews and buying guides for fitness gear, smart home tech, and eco-friendly products."})
print(f"\nSet site description: http={st} -> {repr(s.get('description') if isinstance(s, dict) else s)[:90]}")

print("\n--- SUMMARY ---")
for ok, st, pid, slug_recv, status_recv, title in results:
    print(f"  {'OK ' if ok else 'ERR'} id={pid:<4} status={status_recv:<8} slug={slug_recv!r}  {title}")
