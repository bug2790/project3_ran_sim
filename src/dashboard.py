"""Visual demo dashboard generator.

Reads the sandbox logs (activity.jsonl, mock_events.jsonl), the manifest,
and the recovery report, then renders a SINGLE self-contained HTML file
with inline data and vanilla SVG charts. No internet / CDN required, so it
runs inside a network-isolated VM. Open the file in any browser.

Run:  python -m src.cli dashboard
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from src.common.config import LabConfig
from src.common.paths import SandboxGuard


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def _read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def collect(guard: SandboxGuard) -> dict:
    activity = _read_jsonl(guard.logs / "activity.jsonl")
    events = _read_jsonl(guard.logs / "mock_events.jsonl")
    manifest = _read_json(guard.manifest_path)
    recovery = _read_json(guard.recovered / "recovery_report.json")

    files = manifest.get("files", [])
    category_counts = Counter(f.get("category", "other") for f in files)
    total_size = sum(f.get("size_bytes", 0) for f in files)

    status_counts = Counter(r.get("processing_status", "?") for r in activity)
    severity_counts = Counter(e.get("severity", "?") for e in events)
    event_type_counts = Counter(e.get("event_type", "?") for e in events)

    rec_summary = recovery.get("summary", {})

    return {
        "experiment_id": manifest.get("experiment_id")
        or (activity[0]["experiment_id"] if activity else "N/A"),
        "generated_at": manifest.get("generated_at", "N/A"),
        "totals": {
            "synthetic_files": len(files),
            "total_size_bytes": total_size,
            "encrypted": status_counts.get("SUCCESS", 0),
            "recovered": rec_summary.get("recovered", 0),
            "verified": rec_summary.get("verified", 0),
            "failed": rec_summary.get("failed", 0),
        },
        "category_counts": dict(category_counts),
        "status_counts": dict(status_counts),
        "severity_counts": dict(severity_counts),
        "event_type_counts": dict(event_type_counts),
        "activity": activity,
        "events": events,
        "algorithm": activity[0]["algorithm"] if activity else "N/A",
    }


def render(data: dict) -> str:
    payload = json.dumps(data)
    # The HTML/CSS/JS below is fully self-contained (no external requests).
    return _TEMPLATE.replace("/*__DATA__*/", payload)


def build(config: LabConfig, guard: SandboxGuard) -> Path:
    guard.ensure_layout()
    data = collect(guard)
    html = render(data)
    out = guard.workspace / "dashboard.html"
    out.write_text(html, encoding="utf-8")
    return out


_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lab Simulator — Demo Dashboard</title>
<style>
  :root{
    --surface-1:#ffffff; --page:#f9f9f9; --text-primary:#191919;
    --text-secondary:#666666; --grid:#e7e7e7; --baseline:#c2c2c2;
    --border:rgba(11,11,11,0.10);
    --series-1:#257de0; --seq-strong:#1757ac; --seq-soft:#9dc8f7;
    --good:#0aac23; --warning:#fbb315; --critical:#dc3c3d; --info:#257de0;
  }
  :root[data-theme="dark"]{
    --surface-1:#191919; --page:#0b0b0b; --text-primary:#efefef;
    --text-secondary:#9c9c9c; --grid:#303030; --baseline:#474747;
    --border:rgba(255,255,255,0.10);
    --series-1:#338ced; --seq-strong:#84b9f3; --seq-soft:#1b64be;
    --good:#0aac23; --warning:#fbb315; --critical:#dc3c3d; --info:#338ced;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--page);color:var(--text-primary);
    font-family:system-ui,-apple-system,"Segoe UI",sans-serif;}
  header{padding:24px 32px;border-bottom:1px solid var(--border);
    display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;}
  h1{font-size:20px;margin:0;}
  .sub{color:var(--text-secondary);font-size:13px;margin-top:4px;}
  .wrap{padding:24px 32px;max-width:1100px;margin:0 auto;}
  .tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-bottom:28px;}
  .tile{background:var(--surface-1);border:1px solid var(--border);border-radius:10px;padding:16px 18px;}
  .tile .val{font-size:30px;font-weight:650;}
  .tile .lbl{color:var(--text-secondary);font-size:12px;margin-top:4px;text-transform:uppercase;letter-spacing:.04em;}
  .tile.good .val{color:var(--good);}
  .tile.bad .val{color:var(--critical);}
  .grid2{display:grid;grid-template-columns:1fr 1fr;gap:24px;}
  @media(max-width:820px){.grid2{grid-template-columns:1fr;}}
  .card{background:var(--surface-1);border:1px solid var(--border);border-radius:10px;padding:18px 20px;margin-bottom:24px;}
  .card h2{font-size:14px;margin:0 0 16px;}
  .legend{display:flex;gap:16px;flex-wrap:wrap;font-size:12px;color:var(--text-secondary);margin-top:8px;}
  .legend span{display:inline-flex;align-items:center;gap:6px;}
  .sw{width:11px;height:11px;border-radius:3px;display:inline-block;}
  table{width:100%;border-collapse:collapse;font-size:12.5px;}
  th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--grid);}
  th{color:var(--text-secondary);font-weight:600;text-transform:uppercase;font-size:11px;letter-spacing:.03em;}
  td.num{font-variant-numeric:tabular-nums;}
  .pill{display:inline-block;padding:2px 8px;border-radius:20px;font-size:11px;font-weight:600;}
  .pill.ok{background:rgba(10,172,35,.14);color:var(--good);}
  .pill.warn{background:rgba(251,179,21,.16);color:#8a5e00;}
  :root[data-theme="dark"] .pill.warn{color:var(--warning);}
  button.toggle{background:var(--surface-1);border:1px solid var(--border);color:var(--text-primary);
    border-radius:8px;padding:8px 14px;cursor:pointer;font-size:13px;}
  .bar-row{display:flex;align-items:center;gap:10px;margin-bottom:9px;font-size:12.5px;}
  .bar-row .name{width:92px;color:var(--text-secondary);text-transform:capitalize;}
  .bar-track{flex:1;background:var(--grid);border-radius:4px;height:18px;position:relative;overflow:hidden;}
  .bar-fill{height:100%;border-radius:4px;}
  .bar-row .cnt{width:26px;text-align:right;font-variant-numeric:tabular-nums;}
  .note{color:var(--text-secondary);font-size:12px;margin-top:10px;}
  footer{padding:16px 32px;color:var(--text-secondary);font-size:12px;border-top:1px solid var(--border);}
</style>
</head>
<body>
<header>
  <div>
    <h1>Controlled File Security Simulator — Demo Dashboard</h1>
    <div class="sub" id="meta"></div>
  </div>
  <button class="toggle" id="themeBtn">Toggle dark mode</button>
</header>
<div class="wrap">
  <div class="tiles" id="tiles"></div>

  <div class="grid2">
    <div class="card">
      <h2>Synthetic files by category</h2>
      <div id="catChart"></div>
      <div class="note">Single measure (file count); one sequential hue, values labelled directly.</div>
    </div>
    <div class="card">
      <h2>Mock security events by severity</h2>
      <div id="sevChart"></div>
      <div class="legend">
        <span><i class="sw" style="background:var(--info)"></i>INFO</span>
        <span><i class="sw" style="background:var(--warning)"></i>WARNING</span>
      </div>
      <div class="note">Status colours (reserved); all events are simulated journal entries.</div>
    </div>
  </div>

  <div class="card">
    <h2>Activity log (per-file encryption operations)</h2>
    <table id="activityTable">
      <thead><tr>
        <th>Timestamp</th><th>Sample file</th><th>Orig ext</th><th>Out ext</th>
        <th>Algorithm</th><th>Key id</th><th>Status</th><th>Integrity</th>
      </tr></thead>
      <tbody></tbody>
    </table>
    <div class="note">Key material is never logged — only a non-reversible key identifier.</div>
  </div>

  <div class="card">
    <h2>Mock security event journal</h2>
    <table id="eventTable">
      <thead><tr><th>Timestamp</th><th>Event id</th><th>Type</th><th>Severity</th><th>Message</th></tr></thead>
      <tbody></tbody>
    </table>
  </div>
</div>
<footer id="foot"></footer>

<script>
const DATA = /*__DATA__*/;

function fmtBytes(n){
  if(n<1024) return n+' B';
  if(n<1048576) return (n/1024).toFixed(1)+' KB';
  return (n/1048576).toFixed(2)+' MB';
}

function tiles(){
  const t=DATA.totals;
  const defs=[
    {v:t.synthetic_files,l:'Synthetic files'},
    {v:fmtBytes(t.total_size_bytes),l:'Total data'},
    {v:t.encrypted,l:'Encrypted'},
    {v:t.recovered,l:'Recovered'},
    {v:t.verified,l:'Verified',cls:'good'},
    {v:t.failed,l:'Failed',cls:t.failed>0?'bad':'good'},
  ];
  document.getElementById('tiles').innerHTML=defs.map(d=>
    `<div class="tile ${d.cls||''}"><div class="val">${d.v}</div><div class="lbl">${d.l}</div></div>`).join('');
}

function hbars(elId, entries, colorFn){
  const max=Math.max(1,...entries.map(e=>e[1]));
  document.getElementById(elId).innerHTML=entries.map(([name,val])=>{
    const w=(val/max*100).toFixed(1);
    return `<div class="bar-row"><div class="name">${name}</div>`+
      `<div class="bar-track"><div class="bar-fill" title="${name}: ${val}" `+
      `style="width:${w}%;background:${colorFn(name)}"></div></div>`+
      `<div class="cnt">${val}</div></div>`;
  }).join('') || '<div class="note">No data yet.</div>';
}

function tables(){
  const a=document.querySelector('#activityTable tbody');
  a.innerHTML=DATA.activity.map(r=>{
    const ok=r.processing_status==='SUCCESS';
    return `<tr><td>${r.timestamp}</td><td>${r.sample_filename}</td><td>${r.original_extension}</td>`+
      `<td>${r.output_extension}</td><td>${r.algorithm}</td><td class="num">${r.key_identifier}</td>`+
      `<td><span class="pill ${ok?'ok':'warn'}">${r.processing_status}</span></td>`+
      `<td>${r.integrity_status}</td></tr>`;
  }).join('') || '<tr><td colspan="8" class="note">Run the demo to populate.</td></tr>';

  const e=document.querySelector('#eventTable tbody');
  e.innerHTML=DATA.events.map(ev=>{
    const warn=ev.severity!=='INFO';
    return `<tr><td>${ev.timestamp}</td><td>${ev.event_id}</td><td>${ev.event_type}</td>`+
      `<td><span class="pill ${warn?'warn':'ok'}">${ev.severity}</span></td><td>${ev.message}</td></tr>`;
  }).join('') || '<tr><td colspan="5" class="note">Run events to populate.</td></tr>';
}

function sevColor(name){return name==='INFO'?'var(--info)':'var(--warning)';}
function catColor(){return 'var(--series-1)';}

document.getElementById('meta').textContent =
  `Experiment ${DATA.experiment_id} · algorithm ${DATA.algorithm} · generated ${DATA.generated_at}`;
document.getElementById('foot').textContent =
  'Academic demonstration — all data synthetic, all operations sandboxed. Originals preserved; recovery verified by SHA-256.';

tiles();
hbars('catChart', Object.entries(DATA.category_counts), catColor);
hbars('sevChart', Object.entries(DATA.severity_counts), sevColor);
tables();

document.getElementById('themeBtn').onclick=()=>{
  const r=document.documentElement;
  r.setAttribute('data-theme', r.getAttribute('data-theme')==='dark'?'light':'dark');
};
</script>
</body>
</html>
"""
