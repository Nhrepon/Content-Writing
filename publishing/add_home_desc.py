import json, base64, urllib.request
cfg = json.load(open('wp_config.json'))
auth = base64.b64encode(f'{cfg["username"]}:{cfg["app_password"]}'.encode()).decode()
site = 'https://smartlifehubs.nhrepon.com/'

content = """<p>Smart Life Hubs is your hands-on guide to the gear that makes everyday life simpler, healthier, and a little more sustainable. We test and review fitness equipment, smart home devices, and eco-friendly products — then turn those findings into honest buying guides you can act on in minutes.</p>

<h2>What we cover</h2>
<ul>
<li><strong>Fitness gear</strong> — walking pads, treadmills, resistance bands, and equipment that helps you move more from home.</li>
<li><strong>Smart home tech</strong> — lights, plugs, cameras, and automation that make your place safer and easier to manage.</li>
<li><strong>Eco-friendly products</strong> — everyday picks that last longer and tread lighter on the planet.</li>
</ul>

<h2>How we review</h2>
<p>We don&rsquo;t do spec-sheet recitations. Every recommendation is built on research first, real-world testing where we can, and a clear comparison — so you can decide fast. Prices, specs, and new releases change, so we revisit our guides regularly to keep them current.</p>

<h2>Our honesty promise</h2>
<p>Smart Life Hubs is reader-supported. Some links on our site are affiliate links, which means we may earn a small commission at no extra cost to you. This never influences our verdicts — we only recommend products we genuinely believe are worth your money. See our full <a href="/affiliate-disclosure/">affiliate disclosure</a> for details.</p>"""

body = json.dumps({"content": content}).encode()
req = urllib.request.Request(site.rstrip('/') + '/wp-json/wp/v2/pages/2', data=body, method='POST')
req.add_header('Authorization', 'Basic ' + auth)
req.add_header('Content-Type', 'application/json')
req.add_header('User-Agent', 'curl/8.9.1')
try:
    with urllib.request.urlopen(req, timeout=40) as r:
        resp = json.loads(r.read().decode())
    c = resp.get('content', {}).get('rendered', '')
    import re
    text = re.sub(r'<[^>]+>', ' ', c)
    text = re.sub(r'\s+', ' ', text).strip()
    print("OK — home page updated")
    print("  content chars:", len(c))
    print("  word count:", len(text.split()))
    print("  excerpt:", resp.get('excerpt', {}).get('rendered', '')[:120])
except urllib.error.HTTPError as e:
    print("ERR:", e.code, e.read().decode()[:500])