"""Browser view: draws each time-ordered money trail to the dealer from the Relate-backed case JSON."""
from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["graph-view"])

PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Trail: __ID__</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:system-ui,sans-serif;margin:24px;background:#0e1116;color:#e6edf3}
h1{font-size:20px;margin:0 0 4px} .sub{color:#8b949e;margin-bottom:16px;font-size:14px}
.chain{margin:18px 0;padding:12px;border:1px solid #30363d;border-radius:8px;overflow-x:auto}
.tag{display:inline-block;padding:2px 8px;border-radius:10px;background:#21262d;font-size:12px;margin-right:6px}
a{color:#58a6ff} table{border-collapse:collapse;font-size:14px} td,th{padding:4px 12px;border-bottom:1px solid #30363d;text-align:left}
</style></head><body>
<h1 id="title"></h1><div class="sub" id="sub"></div>
<div id="chains"></div>
<h3>Linked complaints (other victims whose money reaches the same dealer)</h3>
<div id="linked"></div>
<script>
const id = "__ID__";
const NS = "http://www.w3.org/2000/svg";
const el = (n, a, t) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (t) e.textContent = t; return e; };
fetch("/case/" + encodeURIComponent(id) + "/json").then(r => r.json()).then(d => {
  document.getElementById("title").textContent = "Case file: " + d.account + " (" + d.role + ")";
  document.getElementById("sub").textContent = d.complaints.length + " complaints, " + d.chain_count +
    " time-ordered trail(s) to dealer " + (d.dealers || []).join(", ") + " | graph engine: Relate single file";
  const box = document.getElementById("chains");
  if (!d.chains.length) box.textContent = "No trail to a dealer from this account.";
  d.chains.forEach((c, i) => {
    const W = 150, H = 150, n = c.accounts.length, w = 60 + n * W;
    const svg = el("svg", {width: w, height: H, viewBox: "0 0 " + w + " " + H});
    svg.appendChild(el("defs", {})).innerHTML = '<marker id="ar' + i + '" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#8b949e"/></marker>';
    c.accounts.forEach((a, k) => {
      const x = 30 + k * W, last = k === n - 1;
      svg.appendChild(el("rect", {x: x, y: 40, width: 100, height: 36, rx: 8, fill: last ? "#da3633" : (k === 0 ? "#1f6feb" : "#30363d")}));
      svg.appendChild(el("text", {x: x + 50, y: 62, "text-anchor": "middle", fill: "#fff", "font-size": 13}, a));
      if (k < n - 1) {
        svg.appendChild(el("line", {x1: x + 100, y1: 58, x2: x + W - 2, y2: 58, stroke: "#8b949e", "stroke-width": 2, "marker-end": "url(#ar" + i + ")"}));
        svg.appendChild(el("text", {x: x + 125, y: 36, "text-anchor": "middle", fill: "#e6edf3", "font-size": 12}, "Rs " + Math.round(c.amounts[k]).toLocaleString()));
        svg.appendChild(el("text", {x: x + 125, y: 100, "text-anchor": "middle", fill: "#8b949e", "font-size": 11}, (c.times[k] || "").slice(5, 16)));
        svg.appendChild(el("text", {x: x + 125, y: 116, "text-anchor": "middle", fill: "#8b949e", "font-size": 11}, c.channels[k] || ""));
      }
    });
    const wrap = document.createElement("div"); wrap.className = "chain";
    const t = document.createElement("div"); t.innerHTML = '<span class="tag">trail ' + (i + 1) + '</span>';
    wrap.appendChild(t); wrap.appendChild(svg); box.appendChild(wrap);
  });
  const L = document.getElementById("linked");
  if (!d.linked_complaints || !d.linked_complaints.length) { L.textContent = "None."; return; }
  const tb = document.createElement("table");
  tb.innerHTML = "<tr><th>Account</th><th>Victims</th><th>Loss (Rs)</th></tr>";
  d.linked_complaints.forEach(x => {
    const r = tb.insertRow(); const a = document.createElement("a");
    a.href = "/graph/" + encodeURIComponent(x.account); a.textContent = x.account;
    r.insertCell().appendChild(a); r.insertCell().textContent = x.victims; r.insertCell().textContent = Math.round(x.loss).toLocaleString();
  });
  L.appendChild(tb);
}).catch(e => { document.getElementById("title").textContent = "Could not load case: " + e; });
</script></body></html>"""


@router.get("/graph/{account_id}", response_class=HTMLResponse)
def graph_page(account_id: str):
    safe = "".join(ch for ch in account_id if ch.isalnum() or ch in "_-")
    return PAGE.replace("__ID__", safe)
