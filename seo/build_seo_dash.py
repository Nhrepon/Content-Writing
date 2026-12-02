#!/usr/bin/env python3
"""Build self-contained SEO dashboard HTML from seo_audit_public.json.
Usage: python build_seo_dash.py  ->  seo_dashboard.html (open in browser, no server)
"""
import json, html, datetime

d = json.load(open("seo_audit_public.json", encoding="utf-8"))
a = d["audit"]
rows = d["posts"]
posts = [r for r in rows if r["has_article"]]
pages = [r for r in rows if not r["has_article"]]

def esc(s):
    return html.escape(str(s), quote=True)

def badge(score):
    cls = "s-green" if score >= 90 else ("s-yellow" if score >= 75 else "s-red")
    return f'<span class="score {cls}">{score}</span>'

kpi = [
    ("Avg Score", f'{a["avg_score"]}/100', "all "+str(a["fetched"])+" URLs"),
    ("90+ posts", str(sum(1 for r in posts if r["score"] >= 90)), f'of {len(posts)} posts'),
    ("Need work", str(sum(1 for r in posts if r["score"] < 80)), "score <80"),
    ("No internal link", str(a["no_internal_link"]), "crawl equity"),
    ("No FAQ", str(a["no_faq"]), "missing schema"),
    ("Thin <600w", str(a["thin_lt600"]), "content depth"),
]

issues = [
    ("Keyword not in H2", a["kw_not_h2"]),
    ("Density off-range", a["density_off"]),
    ("Related block mixed", a["has_related_block"]),
    ("No FAQ block", a["no_faq"]),
    ("No Article schema", a["no_article"]),
    ("Title length off", a["title_off"]),
    ("Thin <600 words", a["thin_lt600"]),
    ("Multi H1", a["multi_h1"]),
    ("No H2", a["no_h2"]),
    ("Slug >14 words", a["slug_long"]),
    ("Slug has year", a["slug_year"]),
    ("Desc missing", a["desc_missing"]),
]

dist = {int(k): v for k, v in a["score_dist"].items()}
dist_labels = [f"{i}-{i+9}" for i in sorted(dist)]
dist_vals = [dist[i] for i in sorted(dist)]

post_rows = []
for r in sorted(posts, key=lambda x: x["score"]):
    post_rows.append(
        f'<tr><td>{badge(r["score"])}</td><td class="slug">{esc(r["slug"])}</td>'
        f'<td>{r["word_count"]}</td><td>{r["internal"]}</td>'
        f'<td>{"y" if r["has_faq"] else "n"}</td><td>{"y" if r["kw_in_h2"] else "n"}</td>'
        f'<td>{r["density"]}</td><td class="tt">{esc(r["title"][:60])}</td></tr>'
    )
worst = "".join(
    f'<div class="wrow"><span class="score {("s-green" if r["score"]>=90 else "s-yellow" if r["score"]>=75 else "s-red")}">{r["score"]}</span>'
    f'<span class="wslug">{esc(r["slug"])}</span><span class="wmeta">{r["word_count"]}w · in={r["internal"]} · faq={r["has_faq"]} · dens={r["density"]}</span></div>'
    for r in sorted(posts, key=lambda x: x["score"])[:20])
best = "".join(
    f'<div class="wrow"><span class="score s-green">{r["score"]}</span>'
    f'<span class="wslug">{esc(r["slug"])}</span><span class="wmeta">{r["word_count"]}w</span></div>'
    for r in sorted(posts, key=lambda x: -x["score"])[:10])

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

HTML = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Smart Life Hubs — SEO Audit Dashboard</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
:root {{ --bg:#0f1420; --card:#171e2e; --card2:#1d2740; --txt:#e8edf7; --mut:#8b97ad; --grn:#2ecc71; --yel:#f1c40f; --red:#e74c3c; --acc:#4ea1ff; }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
body {{ background:var(--bg); color:var(--txt); font:14px/1.45 'Segoe UI',system-ui,sans-serif; padding:24px; }}
h1 {{ font-size:22px; margin-bottom:4px; }} h2 {{ font-size:16px; margin:26px 0 10px; color:var(--acc); }}
.sub {{ color:var(--mut); margin-bottom:18px; }}
.kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin-bottom:22px; }}
.kpi {{ background:var(--card); border-radius:10px; padding:14px 16px; border:1px solid #243047; }}
.kpi .v {{ font-size:26px; font-weight:700; }} .kpi .l {{ color:var(--mut); font-size:12px; margin-top:2px; }}
.grid {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
.card {{ background:var(--card); border-radius:10px; padding:16px; border:1px solid #243047; }}
canvas {{ max-height:300px; }}
.issues li {{ list-style:none; display:flex; justify-content:space-between; padding:7px 0; border-bottom:1px dashed #243047; }}
.issues li:last-child {{ border:0; }} .issues .n {{ color:var(--mut); }}
.score {{ display:inline-block; min-width:34px; text-align:center; font-weight:700; padding:2px 6px; border-radius:6px; font-size:12px; }}
.s-green {{ background:rgba(46,204,113,.15); color:var(--grn); }} .s-yellow {{ background:rgba(241,196,15,.15); color:var(--yel); }} .s-red {{ background:rgba(231,76,60,.15); color:var(--red); }}
table {{ width:100%; border-collapse:collapse; font-size:12.5px; }}
th,td {{ padding:6px 8px; text-align:left; border-bottom:1px solid #243047; white-space:nowrap; }}
th {{ color:var(--mut); font-weight:600; cursor:pointer; user-select:none; position:sticky; top:0; background:var(--card); }}
.slug {{ max-width:340px; overflow:hidden; text-overflow:ellipsis; }} .tt {{ color:var(--mut); max-width:220px; overflow:hidden; text-overflow:ellipsis; }}
.tblwrap {{ max-height:520px; overflow:auto; border-radius:10px; border:1px solid #243047; background:var(--card); }}
.wrow {{ display:flex; gap:10px; align-items:baseline; padding:7px 0; border-bottom:1px dashed #1d2740; }}
.wslug {{ flex:1; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }} .wmeta {{ color:var(--mut); font-size:11.5px; }}
.filters {{ margin:12px 0; display:flex; gap:10px; flex-wrap:wrap; align-items:center; }}
input,select {{ background:var(--card2); color:var(--txt); border:1px solid #2c3a58; border-radius:6px; padding:6px 10px; font-size:13px; }}
.foot {{ color:var(--mut); font-size:11.5px; margin-top:18px; }}
@media(max-width:900px) {{ .grid {{ grid-template-columns:1fr; }} }}
</style></head><body>
<h1>Smart Life Hubs — SEO Audit</h1>
<div class="sub">GENERATED {now} · {a["fetched"]} URLs from sitemap.xml · {len(posts)} posts scored · avg {a["avg_score"]}/100 · no REST auth needed (public render)</div>

<div class="kpis">
  <div class="kpi"><div class="v">{a["avg_score"]}</div><div class="l">Average score /100</div></div>
  <div class="kpi"><div class="v">{sum(1 for r in posts if r["score"]>=90)}</div><div class="l">Posts ≥90<br>{len(posts)} total posts</div></div>
  <div class="kpi"><div class="v">{sum(1 for r in posts if r["score"]<80)}</div><div class="l">Posts &lt;80 need work</div></div>
  <div class="kpi"><div class="v">{a["no_internal_link"]}</div><div class="l">No internal links</div></div>
  <div class="kpi"><div class="v">{a["no_faq"]}</div><div class="l">Missing FAQ block</div></div>
  <div class="kpi"><div class="v">{a["thin_lt600"]}</div><div class="l">Thin posts &lt;600w</div></div>
</div>

<div class="grid">
  <div class="card"><h2>Score distribution</h2><canvas id="dist"></canvas></div>
  <div class="card"><h2>Issue counts</h2><ul class="issues" id="issues"></ul></div>
</div>

<div class="card" style="margin-top:14px"><h2>Lowest-scoring posts <span style="color:var(--mut);font-weight:400">(top 20 worst)</span></h2>
<div class="wrow"><span style="width:34px">sc</span><span class="wslug">slug</span><span class="wmeta">details</span></div>{worst}</div>

<div class="grid" style="margin-top:14px"><div class="card"><h2>Strongest posts (10)</h2>{best}</div>
<div class="card"><h2>Full post list — {len(posts)} rows</h2>
<div class="filters"><input id="q" placeholder="search slug…" oninput="apply()">
<select id="min" onchange="apply()"><option value="0">any score</option><option value="80">≥80</option><option value="90">≥90</option><option value="60">&lt;80 only</option></select>
<span style="color:var(--mut)">click column to sort</span></div>
<div class="tblwrap"><table><thead><tr>
<th onclick="sort(0)">score</th><th onclick="sort(1)">slug</th><th onclick="sort(2)">words</th><th onclick="sort(3)">in.links</th><th onclick="sort(4)">faq</th><th onclick="sort(5)">kwH2</th><th onclick="sort(6)">dens</th><th>title</th>
</tr></thead><tbody id="tb"></tbody></table></div></div></div>

<div class="foot">Data: seo_audit_public.json · scores = same model as seo_checker.py · faq/kwH2/dens = on-page signals from rendered HTML · "in.links" = internal links on page (theme nav inflates; footer/nav not excluded).</div>

<script>
const DATA = __DATA__;
const distLabels = {json.dumps(dist_labels)};
const distVals = {json.dumps(dist_vals)};
function initChart(){{
  try {{
    new Chart(document.getElementById('dist'), {{
      type:'bar',
      data:{{ labels:distLabels, datasets:[{{ data:distVals, backgroundColor:'#4ea1ff', borderRadius:4 }}] }},
      options:{{ plugins:{{ legend:{{display:false}}, tooltip:{{callbacks:{{label:(c)=>c.parsed.y+' URLs'}}}} }},
        scales:{{ y:{{ beginAtZero:true, ticks:{{color:'#8b97ad'}} }}, x:{{ ticks:{{color:'#8b97ad'}} }} }},
        maintainAspectRatio:false }}
    }});
  }} catch(e) {{
    document.getElementById('dist').insertAdjacentHTML('afterend','<div style="color:#e74c3c;font-size:12px">chart error: '+e.message+'</div>');
  }}
}}
window.addEventListener('load', initChart);
const issues = {json.dumps(issues)};
document.getElementById('issues').innerHTML = issues.map(([k,v])=>
  `<li><span>${{k}}</span><span class="n">${{v}}</span></li>`).join('');
let sortIdx=0, sortAsc=true;
function sort(i){{ if(sortIdx===i)sortAsc=!sortAsc; else{{sortIdx=i;sortAsc=true;}} apply(); }}
function apply(){{
  const q=document.getElementById('q').value.toLowerCase().trim();
  const minv=parseInt(document.getElementById('min').value);
  let rows=DATA.filter(r=>r.has_article)
    .filter(r=>r.score>=minv)
    .filter(r=>!q||r.slug.includes(q));
  rows.sort((a,b)=>{{ const k=sortIdx;
    const va=[a.score,a.slug,a.word_count,a.internal,a.has_faq?1:0,a.kw_in_h2?1:0,a.density][k];
    const vb=[b.score,b.slug,b.word_count,b.internal,b.has_faq?1:0,b.kw_in_h2?1:0,b.density][k];
    if(typeof va==='string') return sortAsc?va.localeCompare(vb):vb.localeCompare(va);
    return sortAsc?va-vb:vb-va; }});
  const tb=document.getElementById('tb');
  tb.innerHTML=rows.map(r=>`<tr><td><span class="score ${{r.score>=90?'s-green':r.score>=75?'s-yellow':'s-red'}}">${{r.score}}</span></td><td class="slug">${{r.slug}}</td><td>${{r.word_count}}</td><td>${{r.internal}}</td><td>${{r.has_faq?'y':'n'}}</td><td>${{r.kw_in_h2?'y':'n'}}</td><td>${{r.density}}</td><td class="tt">${{r.title}}</td></tr>`).join('');
}}
apply();
</script>
</body></html>"""

DATA_JSON = json.dumps(posts)
HTML = HTML.replace("__DATA__", DATA_JSON)
open("seo_dashboard.html", "w", encoding="utf-8").write(HTML)
print("Wrote seo_dashboard.html  (%d KB, %d posts)" % (len(HTML) // 1024, len(posts)))