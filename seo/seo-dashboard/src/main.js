import { Chart, BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend } from 'chart.js';
import './style.css';

Chart.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend);

import bundled from '../data/seo_audit_public.json' with { type: 'json' };

const API = 'http://127.0.0.1:8787';
const $ = (sel) => document.querySelector(sel);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

let state = bundled; // {site, scanned_at, audit, posts}
let chart = null;
let sortIdx = 0;
let sortAsc = true;

function badge(score) {
  const cls = score >= 90 ? 's-green' : score >= 75 ? 's-yellow' : 's-red';
  return `<span class="score ${cls}">${score}</span>`;
}

const app = $('#app');
app.innerHTML = `
<h1>SEO Audit Dashboard</h1>
<div class="sub">On-page audit from sitemap · live scan any site below · bundled sample preloaded</div>

<div class="urlbar">
  <input id="url" type="url" placeholder="https://example.com" spellcheck="false">
  <button id="go">Audit ▸</button>
</div>
<div id="status" class="status"></div>

<div class="kpis" id="kpis"></div>

<div class="grid">
  <div class="card"><h2>Score distribution</h2><div class="chart-wrap"><canvas id="dist"></canvas></div></div>
  <div class="card"><h2>Issue counts</h2><ul class="issues" id="issues"></ul></div>
</div>

<div class="card" style="margin-top:14px"><h2>Lowest-scoring posts <span style="color:var(--mut);font-weight:400">(top 20 worst)</span></h2>
<div class="wrow"><span style="width:34px">sc</span><span class="wslug">slug</span><span class="wmeta">details</span></div>
<div id="worst"></div></div>

<div class="grid" style="margin-top:14px">
  <div class="card"><h2>Strongest posts (10)</h2><div id="best"></div></div>
  <div class="card"><h2>Post list</h2>
    <div class="filters">
      <input id="q" placeholder="search slug…" oninput="window.__apply()">
      <select id="min" onchange="window.__apply()">
        <option value="0">any score</option><option value="80">≥80</option>
        <option value="90">≥90</option><option value="60">&lt;80 only</option>
      </select>
      <span style="color:var(--mut)">click column to sort</span>
    </div>
    <div id="rows-header" class="rows-header"></div>
    <div class="tblwrap"><table><thead><tr>
      <th onclick="window.__sort(0)">score</th><th onclick="window.__sort(1)">slug</th><th onclick="window.__sort(2)">words</th>
      <th onclick="window.__sort(3)">in.links</th><th onclick="window.__sort(4)">faq</th><th onclick="window.__sort(5)">kwH2</th>
      <th onclick="window.__sort(6)">dens</th><th>title</th>
    </tr></thead><tbody id="tb"></tbody></table></div>
  </div>
</div>

<div class="foot" id="foot"></div>
`;

const foot = $('#foot');
foot.innerHTML = `Data: <span id="srcname">bundled seo_audit_public.json</span> · scores = same model as seo_checker.py · "in.links" = internal links on page (theme nav inflates) · Live scan: your own REST-free audit server (<a href="${API}/health" target="_blank">${API}</a>).`;

function render() {
  const a = state.audit;
  const posts = state.posts.filter((r) => r.has_article);
  $('#kpis').innerHTML = `
    <div class="kpi"><div class="v">${a.avg_score}</div><div class="l">Average score /100</div></div>
    <div class="kpi"><div class="v">${posts.filter((r) => r.score >= 90).length}</div><div class="l">Posts ≥90<br>${posts.length} total posts</div></div>
    <div class="kpi"><div class="v">${posts.filter((r) => r.score < 80).length}</div><div class="l">Posts &lt;80 need work</div></div>
    <div class="kpi"><div class="v">${a.no_internal_link}</div><div class="l">No internal links</div></div>
    <div class="kpi"><div class="v">${a.no_faq}</div><div class="l">Missing FAQ block</div></div>
    <div class="kpi"><div class="v">${a.thin_lt600}</div><div class="l">Thin posts &lt;600w</div></div>`;

  $('#issues').innerHTML = [
    ['Keyword not in H2', a.kw_not_h2], ['Density off-range', a.density_off], ['Related block mixed', a.has_related_block],
    ['No FAQ block', a.no_faq], ['No Article schema', a.no_article], ['Title length off', a.title_off],
    ['Thin <600 words', a.thin_lt600], ['Multi H1', a.multi_h1], ['No H2', a.no_h2],
    ['Slug >14 words', a.slug_long], ['Slug has year', a.slug_year], ['Desc missing', a.desc_missing],
  ].map(([k, v]) => `<li><span>${esc(k)}</span><span class="n">${v}</span></li>`).join('');

  const worst = [...posts].sort((x, y) => x.score - y.score).slice(0, 20);
  $('#worst').innerHTML = worst.map((r) => `<div class="wrow">${badge(r.score)}<span class="wslug">${esc(r.slug)}</span><span class="wmeta">${r.word_count}w · in=${r.internal} · faq=${r.has_faq} · dens=${r.density}</span></div>`).join('');
  const best = [...posts].sort((x, y) => y.score - x.score).slice(0, 10);
  $('#best').innerHTML = best.map((r) => `<div class="wrow">${badge(r.score)}<span class="wslug">${esc(r.slug)}</span><span class="wmeta">${r.word_count}w</span></div>`).join('');

  $('#rows-header').textContent = `Full post list — ${posts.length} rows (${state.site})`;

  const labels = Object.keys(a.score_dist).sort((x, y) => +x - +y);
  const vals = labels.map((l) => a.score_dist[l]);
  if (chart) chart.destroy();
  chart = new Chart($('#dist'), {
    type: 'bar',
    data: { labels, datasets: [{ data: vals, backgroundColor: '#4ea1ff', borderRadius: 4 }] },
    options: {
      plugins: { legend: { display: false }, tooltip: { callbacks: { label: (c) => c.parsed.y + ' URLs' } } },
      scales: { y: { beginAtZero: true, ticks: { color: '#8b97ad' } }, x: { ticks: { color: '#8b97ad' } } },
      maintainAspectRatio: false,
    },
  });
  apply();
}

window.__sort = (i) => {
  if (sortIdx === i) sortAsc = !sortAsc; else { sortIdx = i; sortAsc = true; }
  apply();
};
window.__apply = apply;
function apply() {
  const q = $('#q').value.toLowerCase().trim();
  const minv = parseInt($('#min').value, 10);
  let rl = state.posts.filter((r) => r.has_article && r.score >= minv).filter((r) => !q || r.slug.includes(q));
  const key = (r) => [r.score, r.slug, r.word_count, r.internal, r.has_faq ? 1 : 0, r.kw_in_h2 ? 1 : 0, r.density][sortIdx];
  rl.sort((x, y) => {
    const av = key(x), bv = key(y);
    if (typeof av === 'string') return sortAsc ? av.localeCompare(bv) : bv.localeCompare(av);
    return sortAsc ? av - bv : bv - av;
  });
  $('#tb').innerHTML = rl.map((r) => `<tr><td>${badge(r.score)}</td><td class="slug">${esc(r.slug)}</td><td>${r.word_count}</td><td>${r.internal}</td><td>${r.has_faq ? 'y' : 'n'}</td><td>${r.kw_in_h2 ? 'y' : 'n'}</td><td>${r.density}</td><td class="tt">${esc(r.title)}</td></tr>`).join('');
}

// ---- live scan ----
async function runAudit() {
  const url = $('#url').value.trim();
  if (!url) { $('#status').textContent = 'Enter a URL first.'; return; }
  $('#status').className = 'status busy';
  $('#status').textContent = `Scanning ${url} — fetching sitemap…`;
  try {
    const r = await fetch(`${API}/audit?url=${encodeURIComponent(url)}`);
    const data = await r.json();
    if (data.error) { $('#status').className = 'status err'; $('#status').textContent = 'Error: ' + data.error; return; }
    state = data;
    $('#srcname').textContent = `live scan: ${data.site} (${data.scanned_at})`;
    $('#status').className = 'status';
    $('#status').textContent = `Done — ${data.audit.fetched} URLs fetched, avg ${data.audit.avg_score}/100.`;
    render();
  } catch (e) {
    $('#status').className = 'status err';
    $('#status').textContent = 'Scan failed: ' + e.message + (e.message.includes('Failed to fetch') ? ' — is the audit server running? (python server/audit_server.py)' : '');
  }
}
$('#go').addEventListener('click', runAudit);
$('#url').addEventListener('keydown', (e) => { if (e.key === 'Enter') runAudit(); });

render();