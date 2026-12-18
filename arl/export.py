import json
from datetime import datetime
from pathlib import Path

from arl.storage import get_case_results, list_runs

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Agent Reliability Lab</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
:root{--bg:#0b1020;--card:#131a2e;--card2:#18213a;--line:#25304f;--text:#e6eaf5;--muted:#8b97b5;--green:#34d399;--amber:#fbbf24;--red:#f87171;--blue:#60a5fa;--violet:#a78bfa}
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(1200px 600px at 10% -10%,#1b2750 0,transparent 60%),var(--bg);color:var(--text);font-family:Inter,"Segoe UI",system-ui,sans-serif;line-height:1.5}
.wrap{max-width:1240px;margin:0 auto;padding:36px 24px 80px}
.hero{display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:12px;margin-bottom:24px}
h1{margin:0;font-size:34px;letter-spacing:-.02em;background:linear-gradient(90deg,#fff,var(--violet));-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:var(--muted);margin-top:4px}
.stamp{color:var(--muted);font-size:13px;border:1px solid var(--line);padding:6px 12px;border-radius:999px}
.label{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.08em}
.grid3{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px;margin-bottom:16px}
.grid4{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-bottom:16px}
.card{background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:16px;padding:20px;margin-bottom:16px}
.grid3 .card,.grid4 .card{margin-bottom:0}
.big{font-size:36px;font-weight:700;margin-top:4px;letter-spacing:-.02em}
.small{font-size:13px;color:var(--muted);margin-top:2px}
h2{font-size:16px;margin:0;font-weight:600}
.section-title{font-size:13px;margin:26px 0 10px;font-weight:600;color:var(--muted);text-transform:uppercase;letter-spacing:.1em}
.up{color:var(--green)}.down{color:var(--red)}.flat{color:var(--muted)}
.pill{display:inline-block;padding:2px 10px;border-radius:999px;font-size:12px;font-weight:600}
.pass{background:rgba(52,211,153,.16);color:var(--green)}
.fail{background:rgba(248,113,113,.16);color:var(--red)}
.agent{background:rgba(167,139,250,.16);color:var(--violet)}
.none{background:rgba(139,151,181,.12);color:var(--muted)}
.toolbar{display:flex;gap:18px;flex-wrap:wrap;align-items:flex-end}
.toolbar label{display:flex;flex-direction:column;gap:4px;font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}
select,input[type=text]{background:#0e1427;color:var(--text);border:1px solid var(--line);border-radius:10px;padding:9px 12px;font-size:14px;min-width:210px}
.cmphead{display:flex;align-items:center;gap:14px;margin-bottom:14px;flex-wrap:wrap}
.grade{padding:5px 16px;border-radius:999px;font-weight:700;font-size:13px;letter-spacing:.04em;text-transform:uppercase}
.g-improvement{background:rgba(52,211,153,.18);color:var(--green)}
.g-regression{background:rgba(248,113,113,.18);color:var(--red)}
.g-tradeoff{background:rgba(251,191,36,.18);color:var(--amber)}
.g-tie{background:rgba(139,151,181,.18);color:var(--muted)}
.mrow{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin-bottom:14px}
.metric{background:#0e1427;border:1px solid var(--line);border-radius:12px;padding:14px}
.metric .v{font-size:22px;font-weight:700;margin:2px 0}
.chips{display:flex;gap:8px;flex-wrap:wrap}
.chip{border:1px solid var(--line);background:#0e1427;color:var(--muted);padding:6px 14px;border-radius:999px;font-size:13px;cursor:pointer}
.chip.on{background:var(--violet);color:#0b1020;border-color:var(--violet);font-weight:700}
.mhead{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:12px}
.scroll{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:13px}
th{text-align:left;color:var(--muted);font-weight:500;padding:10px 14px;white-space:nowrap}
td{padding:10px 14px;border-top:1px solid var(--line);vertical-align:top}
tr.row{cursor:pointer}
tr.row:hover td{background:rgba(96,165,250,.06)}
tr.sel td{background:rgba(167,139,250,.10)}
.hl{background:rgba(96,165,250,.07)}
.tag{display:block;font-size:10px;color:var(--blue);text-transform:uppercase;letter-spacing:.08em}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}
.out{background:#0e1427;border:1px solid var(--line);border-radius:12px;padding:14px;white-space:pre-wrap;word-break:break-word;font-size:13px;max-height:220px;overflow:auto}
.chartbox{position:relative;height:250px;margin-top:10px}
.empty{color:var(--muted)}
details.run{background:var(--card);border:1px solid var(--line);border-radius:14px;margin-bottom:10px;overflow:hidden}
details.run summary{list-style:none;cursor:pointer;display:grid;grid-template-columns:70px 1.4fr 1.2fr 1.4fr 110px;gap:12px;align-items:center;padding:14px 18px}
details.run summary::-webkit-details-marker{display:none}
details.run[open] summary{background:var(--card2);border-bottom:1px solid var(--line)}
.bar{height:8px;border-radius:999px;background:#0e1427;overflow:hidden}
.bar i{display:block;height:100%;border-radius:999px}
.rid{font-weight:700;color:var(--blue)}
td.o{color:var(--muted);max-width:340px;word-break:break-word}
@media(max-width:760px){details.run summary{grid-template-columns:1fr 1fr}.two{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <div>
      <h1>Agent Reliability Lab</h1>
      <div class="sub">Testing and regression detection for LLM agents</div>
    </div>
    <div class="stamp" id="stamp"></div>
  </div>

  <div class="section-title">Verified results (from the README experiments)</div>
  <div class="grid3" id="evidence"></div>

  <div class="section-title">Latest run</div>
  <div class="grid4" id="kpis"></div>

  <div class="section-title">Compare runs</div>
  <div class="card toolbar" id="toolbar"></div>
  <div class="card" id="compare"></div>

  <div class="card">
    <div class="mhead">
      <h2>Results matrix (cases by runs)</h2>
      <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
        <div class="chips" id="chips">
          <span class="chip on" data-f="all">All</span>
          <span class="chip" data-f="failures">Failures</span>
          <span class="chip" data-f="regressions">Regressions</span>
          <span class="chip" data-f="different">Different</span>
        </div>
        <input type="text" id="search" placeholder="Search cases or output">
      </div>
    </div>
    <div class="scroll"><table id="matrix"></table></div>
    <div id="detail"></div>
  </div>

  <div class="section-title">Trends</div>
  <div class="grid3">
    <div class="card"><h2>Pass rate by run</h2><div class="chartbox" id="box1"></div></div>
    <div class="card"><h2>Latency, real agents only</h2><div class="chartbox" id="box2"></div></div>
    <div class="card"><h2>Candidate by category</h2><div class="chartbox" id="box3"></div></div>
  </div>

  <div class="section-title">Run history</div>
  <div id="runs"></div>
</div>

<script>
const RUNS = __DATA__;
const STAMP = "__STAMP__";
const EVIDENCE = [
  {k: "Flaky bug fixed", v: "3/10 to 10/10", s: "Empty-input case, baseline vs improved prompt. 95% CI 10.8-60.3% vs 72.2-100%", c: "var(--green)"},
  {k: "Judge vs human labels", v: "90%", s: "Agreement on 20 hand-labeled answers, Cohen's kappa 0.79", c: "var(--violet)"},
  {k: "Planted-bug detection", v: "6/7", s: "85.7% of injected bugs caught. The miss, a rude tone, is a job for the judge", c: "var(--blue)"}
];

const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const pc = v => v >= 90 ? "#34d399" : v >= 60 ? "#fbbf24" : "#f87171";
const fmtMs = v => v >= 1000 ? (v/1000).toFixed(1) + " s" : v >= 1 ? Math.round(v) + " ms" : v.toFixed(3) + " ms";
const byId = {};
RUNS.forEach(r => { byId[r.id] = r; });
const suites = Array.from(new Set(RUNS.map(r => r.suite)));
const lastRun = RUNS[RUNS.length - 1];
const S = {suite: lastRun.suite, base: null, cand: null, filter: "all", q: "", pick: null};
let charts = [];

document.getElementById("stamp").textContent = "Generated " + STAMP;

function suiteRuns() { return RUNS.filter(r => r.suite === S.suite); }
function caseMap(r) { const m = {}; r.cases.forEach(c => { m[c.case_id] = c; }); return m; }

function ensureDefaults() {
  const sr = suiteRuns();
  if (!sr.length) return;
  if (!S.cand || !byId[S.cand] || byId[S.cand].suite !== S.suite) S.cand = sr[sr.length - 1].id;
  if (!S.base || !byId[S.base] || byId[S.base].suite !== S.suite || S.base === S.cand) {
    const others = sr.filter(r => r.id !== S.cand);
    S.base = others.length ? others[others.length - 1].id : null;
  }
}

function readHash() {
  const p = new URLSearchParams(location.hash.slice(1));
  if (p.get("suite") && suites.indexOf(p.get("suite")) >= 0) S.suite = p.get("suite");
  if (p.get("base")) S.base = +p.get("base");
  if (p.get("cand")) S.cand = +p.get("cand");
  if (p.get("filter")) S.filter = p.get("filter");
}
function writeHash() {
  const p = new URLSearchParams({suite: S.suite, cand: String(S.cand), filter: S.filter});
  if (S.base) p.set("base", String(S.base));
  try { history.replaceState(null, "", "#" + p.toString()); } catch (e) {}
}

function grade(b, c) {
  const dp = c.pass_rate - b.pass_rate;
  const ratio = b.avg_latency_ms > 0 ? c.avg_latency_ms / b.avg_latency_ms : 1;
  const faster = ratio < 0.8, slower = ratio > 1.25;
  if (dp > 0) return slower ? {label: "Tradeoff", cls: "g-tradeoff"} : {label: "Improvement", cls: "g-improvement"};
  if (dp < 0) return faster ? {label: "Tradeoff", cls: "g-tradeoff"} : {label: "Regression", cls: "g-regression"};
  if (faster) return {label: "Improvement", cls: "g-improvement"};
  if (slower) return {label: "Regression", cls: "g-regression"};
  return {label: "Tie", cls: "g-tie"};
}

function dPass(d) {
  if (Math.abs(d) < 0.05) return '<span class="flat">no change</span>';
  return '<span class="' + (d > 0 ? "up" : "down") + '">' + (d > 0 ? "&uarr; +" : "&darr; -") + Math.abs(d).toFixed(1) + " pts</span>";
}
function dLat(d) {
  if (Math.abs(d) < 0.05) return '<span class="flat">no change</span>';
  return '<span class="' + (d < 0 ? "up" : "down") + '">' + (d > 0 ? "&uarr; +" : "&darr; -") + fmtMs(Math.abs(d)) + "</span>";
}

function renderEvidence() {
  document.getElementById("evidence").innerHTML = EVIDENCE.map(e =>
    '<div class="card"><div class="label">' + esc(e.k) + '</div><div class="big" style="color:' + e.c + '">' + esc(e.v) + '</div><div class="small">' + esc(e.s) + '</div></div>'
  ).join("");
}

function renderKpis() {
  const prev = RUNS.length > 1 ? RUNS[RUNS.length - 2] : null;
  const failing = lastRun.cases.filter(c => !c.passed).length;
  const dl = prev ? '<div class="small">' + dLat(lastRun.avg_latency_ms - prev.avg_latency_ms) + ' vs previous run</div>' : '<div class="small">first run</div>';
  const dp = prev ? '<div class="small">' + dPass(lastRun.pass_rate - prev.pass_rate) + ' vs previous run</div>' : '<div class="small">first run</div>';
  document.getElementById("kpis").innerHTML =
    '<div class="card"><div class="label">Runs saved</div><div class="big">' + RUNS.length + '</div><div class="small">across ' + suites.length + ' suites</div></div>' +
    '<div class="card"><div class="label">Pass rate</div><div class="big" style="color:' + pc(lastRun.pass_rate) + '">' + lastRun.pass_rate.toFixed(1) + '%</div>' + dp + '</div>' +
    '<div class="card"><div class="label">Avg latency</div><div class="big">' + fmtMs(lastRun.avg_latency_ms) + '</div>' + dl + '</div>' +
    '<div class="card"><div class="label">Failing cases</div><div class="big" style="color:' + (failing ? "var(--red)" : "var(--green)") + '">' + failing + '</div><div class="small">run #' + lastRun.id + ' - ' + esc(lastRun.agent) + '</div></div>';
}

function renderToolbar() {
  const sr = suiteRuns();
  const opt = (r, sel) => '<option value="' + r.id + '"' + (r.id === sel ? " selected" : "") + '>#' + r.id + " - " + esc(r.agent) + " - " + r.pass_rate.toFixed(0) + "%</option>";
  document.getElementById("toolbar").innerHTML =
    '<label>Suite<select id="selSuite">' + suites.map(s => "<option" + (s === S.suite ? " selected" : "") + ">" + esc(s) + "</option>").join("") + "</select></label>" +
    '<label>Baseline<select id="selBase"><option value="">none</option>' + sr.map(r => opt(r, S.base)).join("") + "</select></label>" +
    '<label>Candidate<select id="selCand">' + sr.map(r => opt(r, S.cand)).join("") + "</select></label>";
  document.getElementById("selSuite").onchange = e => { S.suite = e.target.value; S.base = null; S.cand = null; S.pick = null; ensureDefaults(); render(); };
  document.getElementById("selBase").onchange = e => { S.base = e.target.value ? +e.target.value : null; if (S.base === S.cand) S.base = null; render(); };
  document.getElementById("selCand").onchange = e => { S.cand = +e.target.value; if (S.base === S.cand) S.base = null; render(); };
}

function renderCompare() {
  const c = byId[S.cand], b = S.base ? byId[S.base] : null;
  const el = document.getElementById("compare");
  if (!b) {
    el.innerHTML = '<div class="cmphead"><h2>Baseline vs candidate</h2></div><div class="empty">Only one run saved for this suite. Save another run to compare.</div>';
    return;
  }
  const g = grade(b, c);
  const bm = caseMap(b), cm = caseMap(c);
  const ids = Object.keys(cm).filter(id => bm[id]);
  const reg = ids.filter(id => bm[id].passed && !cm[id].passed);
  const fix = ids.filter(id => !bm[id].passed && cm[id].passed);
  const same = ids.length - reg.length - fix.length;
  el.innerHTML =
    '<div class="cmphead"><h2>Baseline #' + b.id + ' (' + esc(b.agent) + ') vs candidate #' + c.id + ' (' + esc(c.agent) + ')</h2><span class="grade ' + g.cls + '">' + g.label + '</span></div>' +
    '<div class="mrow">' +
    '<div class="metric"><div class="label">Pass rate</div><div class="v">' + b.pass_rate.toFixed(0) + '% &rarr; ' + c.pass_rate.toFixed(0) + '%</div>' + dPass(c.pass_rate - b.pass_rate) + '</div>' +
    '<div class="metric"><div class="label">Avg latency</div><div class="v">' + fmtMs(b.avg_latency_ms) + ' &rarr; ' + fmtMs(c.avg_latency_ms) + '</div>' + dLat(c.avg_latency_ms - b.avg_latency_ms) + '</div>' +
    '<div class="metric"><div class="label">Cases</div><div class="v">' + reg.length + ' regressed, ' + fix.length + ' fixed</div><span class="flat">' + same + ' unchanged</span></div>' +
    '</div>' +
    '<div class="chips">' +
    (reg.length ? reg.map(x => '<span class="pill fail">regression: ' + esc(x) + "</span>").join("") : '<span class="pill pass">no regressions</span>') +
    (fix.length ? fix.map(x => '<span class="pill pass">fixed: ' + esc(x) + "</span>").join("") : '<span class="pill none">no fixes</span>') +
    "</div>";
}

function renderMatrix() {
  const sr = suiteRuns();
  const maps = {};
  sr.forEach(r => { maps[r.id] = caseMap(r); });
  const ids = Array.from(new Set(sr.reduce((a, r) => a.concat(r.cases.map(c => c.case_id)), [])));
  const bm = S.base ? maps[S.base] : null, cm = maps[S.cand] || {};
  const q = S.q.trim().toLowerCase();
  const rank = id => {
    const cc = cm[id], bc = bm ? bm[id] : null;
    if (bc && cc && bc.passed && !cc.passed) return 0;
    if (cc && !cc.passed) return 1;
    return 2;
  };
  const rows = ids.filter(id => {
    const cc = cm[id], bc = bm ? bm[id] : null;
    if (S.filter === "failures" && !(cc && !cc.passed)) return false;
    if (S.filter === "regressions" && !(bc && cc && bc.passed && !cc.passed)) return false;
    if (S.filter === "different" && !(bc && cc && bc.passed !== cc.passed)) return false;
    if (q) {
      const hay = (id + " " + (cc ? cc.category + " " + cc.output : "")).toLowerCase();
      if (hay.indexOf(q) < 0) return false;
    }
    return true;
  }).sort((a, b) => rank(a) - rank(b));

  const head = '<thead><tr><th>Case</th><th>Category</th>' + sr.map(r => {
    const tag = r.id === S.cand ? "candidate" : (r.id === S.base ? "baseline" : "");
    return '<th class="' + (tag ? "hl" : "") + '">' + (tag ? '<span class="tag">' + tag + "</span>" : "") + "#" + r.id + " " + esc(r.agent) + "</th>";
  }).join("") + "</tr></thead>";

  const body = rows.map(id => {
    const cat = (cm[id] || sr.map(r => maps[r.id][id]).filter(Boolean)[0] || {}).category || "";
    const cells = sr.map(r => {
      const c = maps[r.id][id];
      const hl = (r.id === S.cand || r.id === S.base) ? "hl" : "";
      if (!c) return '<td class="' + hl + '"><span class="pill none">-</span></td>';
      return '<td class="' + hl + '"><span class="pill ' + (c.passed ? "pass" : "fail") + '">' + (c.passed ? "PASS" : "FAIL") + "</span></td>";
    }).join("");
    return '<tr class="row' + (S.pick === id ? " sel" : "") + '" data-id="' + esc(id) + '"><td>' + esc(id) + '</td><td class="o">' + esc(cat) + "</td>" + cells + "</tr>";
  }).join("");

  document.getElementById("matrix").innerHTML = head + "<tbody>" + (body || '<tr><td colspan="' + (sr.length + 2) + '" class="empty">No cases match this filter.</td></tr>') + "</tbody>";
  document.querySelectorAll("#matrix tr.row").forEach(tr => {
    tr.onclick = () => { S.pick = tr.getAttribute("data-id"); renderMatrix(); renderDetail(); };
  });
}

function renderDetail() {
  const el = document.getElementById("detail");
  if (!S.pick) { el.innerHTML = '<div class="small" style="margin-top:12px">Click a case to compare the baseline and candidate outputs.</div>'; return; }
  const side = (label, run) => {
    if (!run) return '<div><div class="label">' + label + '</div><div class="empty">no baseline selected</div></div>';
    const c = caseMap(run)[S.pick];
    if (!c) return '<div><div class="label">' + label + " - #" + run.id + '</div><div class="empty">case not in this run</div></div>';
    return '<div><div class="label">' + label + " - #" + run.id + " (" + esc(run.agent) + ')</div><div style="margin:6px 0"><span class="pill ' + (c.passed ? "pass" : "fail") + '">' + (c.passed ? "PASS" : "FAIL") + '</span> <span class="small">' + fmtMs(c.latency_ms) + "</span></div>" +
      (c.failures ? '<div class="small down" style="margin-bottom:6px">' + esc(c.failures) + "</div>" : "") +
      '<div class="out">' + esc(c.output || "(empty output)") + "</div></div>";
  };
  el.innerHTML = '<div class="section-title" style="margin-bottom:0">Case: ' + esc(S.pick) + '</div><div class="two">' + side("Baseline", S.base ? byId[S.base] : null) + side("Candidate", byId[S.cand]) + "</div>";
}

function box(id, html) { document.getElementById(id).innerHTML = html; }

function renderCharts() {
  charts.forEach(c => c.destroy());
  charts = [];
  Chart.defaults.color = "#8b97b5";
  Chart.defaults.borderColor = "#25304f";
  Chart.defaults.font.family = 'Inter, "Segoe UI", system-ui, sans-serif';
  const sr = suiteRuns();

  box("box1", "<canvas></canvas>");
  charts.push(new Chart(document.querySelector("#box1 canvas"), {
    type: "bar",
    data: {labels: sr.map(r => "#" + r.id), datasets: [{data: sr.map(r => r.pass_rate), backgroundColor: sr.map(r => pc(r.pass_rate)), borderRadius: 8, maxBarThickness: 44}]},
    options: {maintainAspectRatio: false, plugins: {legend: {display: false}}, scales: {y: {min: 0, max: 100, ticks: {callback: v => v + "%"}}, x: {grid: {display: false}}}}
  }));

  const real = sr.filter(r => r.agent.indexOf("echo") !== 0);
  if (!real.length) {
    box("box2", '<div class="empty">No real-agent runs in this suite yet.</div>');
  } else {
    box("box2", "<canvas></canvas>");
    charts.push(new Chart(document.querySelector("#box2 canvas"), {
      type: "line",
      data: {labels: real.map(r => "#" + r.id), datasets: [{data: real.map(r => r.avg_latency_ms), borderColor: "#60a5fa", backgroundColor: "rgba(96,165,250,.15)", fill: true, tension: .35, pointRadius: 5, pointBackgroundColor: "#60a5fa"}]},
      options: {maintainAspectRatio: false, plugins: {legend: {display: false}, tooltip: {callbacks: {label: i => fmtMs(i.parsed.y)}}}, scales: {y: {beginAtZero: true, ticks: {callback: v => fmtMs(v)}}, x: {grid: {display: false}}}}
    }));
  }

  const cand = byId[S.cand];
  const cats = {};
  cand.cases.forEach(c => {
    const k = c.category || "general";
    cats[k] = cats[k] || {p: 0, f: 0};
    if (c.passed) cats[k].p++; else cats[k].f++;
  });
  const names = Object.keys(cats);
  box("box3", "<canvas></canvas>");
  charts.push(new Chart(document.querySelector("#box3 canvas"), {
    type: "bar",
    data: {labels: names, datasets: [
      {label: "Pass", data: names.map(n => cats[n].p), backgroundColor: "#34d399", borderRadius: 6},
      {label: "Fail", data: names.map(n => cats[n].f), backgroundColor: "#f87171", borderRadius: 6}
    ]},
    options: {maintainAspectRatio: false, scales: {x: {stacked: true, grid: {display: false}}, y: {stacked: true, beginAtZero: true, ticks: {precision: 0}}}}
  }));
}

function renderRuns() {
  document.getElementById("runs").innerHTML = RUNS.slice().reverse().map(r => {
    const rows = r.cases.map(c =>
      "<tr><td>" + esc(c.case_id) + '</td><td class="o">' + esc(c.category) + '</td><td><span class="pill ' + (c.passed ? "pass" : "fail") + '">' + (c.passed ? "PASS" : "FAIL") + "</span></td><td>" + fmtMs(c.latency_ms) + '</td><td class="o">' + esc(c.failures || "") + '</td><td class="o">' + esc((c.output || "").slice(0, 160)) + "</td></tr>"
    ).join("");
    return '<details class="run"><summary><div class="rid">#' + r.id + "</div>" +
      "<div><div>" + esc(r.suite) + '</div><div class="small">' + esc(r.created_at) + "</div></div>" +
      '<div><span class="pill agent">' + esc(r.agent) + "</span></div>" +
      '<div><div style="font-weight:600;color:' + pc(r.pass_rate) + '">' + r.pass_rate.toFixed(0) + '% <span class="small">(' + r.passed + "/" + r.total + ')</span></div><div class="bar"><i style="width:' + r.pass_rate + "%;background:" + pc(r.pass_rate) + '"></i></div></div>' +
      '<div class="small">' + fmtMs(r.avg_latency_ms) + "</div></summary>" +
      '<div class="scroll"><table><thead><tr><th>Case</th><th>Category</th><th>Result</th><th>Latency</th><th>Failures</th><th>Output</th></tr></thead><tbody>' + rows + "</tbody></table></div></details>";
  }).join("");
}

function setChips() {
  document.querySelectorAll("#chips .chip").forEach(ch => {
    ch.classList.toggle("on", ch.getAttribute("data-f") === S.filter);
  });
}

function render() {
  ensureDefaults();
  writeHash();
  renderToolbar();
  renderCompare();
  setChips();
  renderMatrix();
  renderDetail();
  renderCharts();
}

document.querySelectorAll("#chips .chip").forEach(ch => {
  ch.onclick = () => { S.filter = ch.getAttribute("data-f"); setChips(); writeHash(); renderMatrix(); };
});
document.getElementById("search").oninput = e => { S.q = e.target.value; renderMatrix(); };

readHash();
renderEvidence();
renderKpis();
renderRuns();
render();
</script>
</body>
</html>
"""


def build() -> Path:
    runs = list(reversed(list_runs(limit=500)))
    if not runs:
        raise SystemExit("No runs saved yet. Run: python -m arl.cli suites/sample.yaml --save")
    for r in runs:
        r["cases"] = get_case_results(r["id"])
    data = json.dumps(runs).replace("</", "<\\/")
    html = TEMPLATE.replace("__DATA__", data).replace("__STAMP__", datetime.now().strftime("%Y-%m-%d %H:%M"))
    out = Path("docs")
    out.mkdir(exist_ok=True)
    path = out / "index.html"
    path.write_text(html, encoding="utf-8")
    return path


if __name__ == "__main__":
    print(f"Wrote {build()}")
