#!/usr/bin/env python3
"""Build dashboard.html v2: Power BI-style interactive churn dashboard.

Self-contained HTML: inline Plotly + embedded data + client-side slicers
(contract, internet service, payment method, senior citizen, tenure range)
that recompute every KPI card and chart live.
"""
import csv, json, re, pathlib

BASE = pathlib.Path(__file__).parent

# --- extract inline plotly.js from v1 dashboard -----------------------------
v1 = (BASE / "dashboard.html").read_text(encoding="utf-8")
plotly_js = next(s for s in re.findall(r"<script[^>]*>(.*?)</script>", v1, re.S)
                 if "plotly.js" in s[:200])

# --- load and encode data ----------------------------------------------------
CATS = {
    "contract": ["Month-to-month", "One year", "Two year"],
    "internet": ["DSL", "Fiber optic", "No"],
    "payment": ["Electronic check", "Mailed check",
                "Bank transfer (automatic)", "Credit card (automatic)"],
    "techsupport": ["No", "Yes", "No internet service"],
}
data = {k: [] for k in ("contract", "internet", "payment", "senior",
                        "tenure", "monthly", "techsupport", "churn")}
n = 0
with open(BASE / "telco_customer_churn.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        data["contract"].append(CATS["contract"].index(r["Contract"]))
        data["internet"].append(CATS["internet"].index(r["InternetService"]))
        data["payment"].append(CATS["payment"].index(r["PaymentMethod"]))
        data["techsupport"].append(CATS["techsupport"].index(r["TechSupport"]))
        data["senior"].append(int(r["SeniorCitizen"]))
        data["tenure"].append(int(r["tenure"]))
        data["monthly"].append(round(float(r["MonthlyCharges"]), 2))
        data["churn"].append(1 if r["Churn"] == "Yes" else 0)
        n += 1
data["cats"] = CATS
data["n"] = n

# sanity-check the headline numbers so the JS math matches the published metrics
churned = sum(data["churn"])
print("rows", n, "churned", churned, "rate", round(churned / n * 100, 1))
rev = sum(m for m, y in zip(data["monthly"], data["churn"]) if y)
print("monthly revenue at risk", round(rev))
mtm = [i for i, c in enumerate(data["contract"]) if c == 0]
print("mtm churn", round(sum(data["churn"][i] for i in mtm) / len(mtm) * 100, 1))

DATA_JS = json.dumps(data, separators=(",", ":"))

# --- template -----------------------------------------------------------------

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Telco Customer Churn Dashboard</title>
<style>
  :root { --pbi-yellow:#F2C811; --ink:#252423; --mut:#605e5c; --canvas:#f3f2f1;
          --card:#ffffff; --line:#e1dfdd; --bad:#d13438; --good:#107c10; --accent:#0f6cbd; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:"Segoe UI",SegoeUI,"Helvetica Neue",Arial,sans-serif;
         background:var(--canvas); color:var(--ink); }
  .topbar { background:var(--ink); color:#fff; padding:14px 22px; display:flex;
            align-items:baseline; gap:14px; border-bottom:4px solid var(--pbi-yellow); }
  .topbar h1 { font-size:19px; margin:0; font-weight:600; }
  .topbar span { font-size:12.5px; color:#c8c6c4; }
  .layout { display:flex; align-items:flex-start; }
  .filters { width:248px; flex:0 0 248px; padding:14px 12px; position:sticky; top:0; }
  .filters h2 { font-size:12px; letter-spacing:.12em; color:var(--mut); margin:4px 6px 10px;
                display:flex; justify-content:space-between; align-items:center; }
  .filters h2 button { border:1px solid var(--line); background:#fff; border-radius:3px;
                       font-size:11px; padding:3px 8px; cursor:pointer; color:var(--ink); }
  .filters h2 button:hover { background:var(--pbi-yellow); border-color:var(--pbi-yellow); }
  .slicer { background:var(--card); border:1px solid var(--line); border-radius:4px;
            padding:10px 12px; margin-bottom:10px; box-shadow:0 1px 2px rgba(0,0,0,.05); }
  .slicer h3 { margin:0 0 8px; font-size:12.5px; font-weight:600; }
  .chip { display:inline-block; border:1px solid var(--line); border-radius:3px;
          padding:4px 9px; margin:0 5px 6px 0; font-size:12px; cursor:pointer;
          background:#fff; user-select:none; }
  .chip.on { background:var(--ink); color:#fff; border-color:var(--ink); }
  .chip:hover { border-color:var(--ink); }
  .tenure-lab { font-size:12px; color:var(--mut); margin-top:2px; }
  .slicer input[type=range] { width:100%; margin:6px 0 0; accent-color:var(--ink); }
  .counter { font-size:12px; color:var(--mut); text-align:center; margin-top:6px; }
  main { flex:1; padding:16px 18px 30px; min-width:0; }
  .kpis { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-bottom:14px; }
  .kpi { background:var(--card); border:1px solid var(--line); border-left:4px solid var(--pbi-yellow);
         border-radius:4px; padding:12px 14px; box-shadow:0 1px 2px rgba(0,0,0,.05); }
  .kpi .v { font-size:24px; font-weight:700; }
  .kpi .l { font-size:11.5px; color:var(--mut); text-transform:uppercase; letter-spacing:.06em; }
  .grid { display:grid; grid-template-columns:1fr 1fr; gap:12px; }
  .card { background:var(--card); border:1px solid var(--line); border-radius:4px;
          padding:10px 10px 2px; box-shadow:0 1px 2px rgba(0,0,0,.05); }
  .card h3 { margin:2px 4px 4px; font-size:13px; font-weight:600; }
  .card.wide { grid-column:1 / -1; }
  @media (max-width:1100px){ .grid{grid-template-columns:1fr;} .kpis{grid-template-columns:repeat(2,1fr);} }
</style>
</head>
<body>
<header class="topbar">
  <h1>Telco Customer Churn Dashboard</h1>
  <span>IBM sample dataset &middot; 7,043 customers &middot; personal portfolio project</span>
</header>
<div class="layout">
  <aside class="filters">
    <h2>FILTERS <button id="clear">Clear all</button></h2>
    <div class="slicer" data-field="contract"><h3>Contract</h3><div class="chips"></div></div>
    <div class="slicer" data-field="internet"><h3>Internet service</h3><div class="chips"></div></div>
    <div class="slicer" data-field="payment"><h3>Payment method</h3><div class="chips"></div></div>
    <div class="slicer" data-field="senior"><h3>Senior citizen</h3><div class="chips"></div></div>
    <div class="slicer"><h3>Tenure (months)</h3>
      <div class="tenure-lab">from <b id="tminLab">0</b> to <b id="tmaxLab">72</b> months</div>
      <input type="range" id="tmin" min="0" max="72" value="0">
      <input type="range" id="tmax" min="0" max="72" value="72">
    </div>
    <div class="counter" id="counter"></div>
  </aside>
  <main>
    <section class="kpis">
      <div class="kpi"><div class="v" id="kN">-</div><div class="l">Customers</div></div>
      <div class="kpi"><div class="v" id="kRate">-</div><div class="l">Churn rate</div></div>
      <div class="kpi"><div class="v" id="kRev">-</div><div class="l">Monthly revenue at risk</div></div>
      <div class="kpi"><div class="v" id="kTen">-</div><div class="l">Avg tenure (months)</div></div>
    </section>
    <section class="grid">
      <div class="card"><h3>Churn distribution</h3><div id="cDonut"></div></div>
      <div class="card"><h3>Churn rate by tenure</h3><div id="cTenure"></div></div>
      <div class="card"><h3>Churn rate by contract</h3><div id="cContract"></div></div>
      <div class="card"><h3>Churn rate by internet service</h3><div id="cInternet"></div></div>
      <div class="card"><h3>Churn rate by payment method</h3><div id="cPayment"></div></div>
      <div class="card"><h3>Churn rate by tech support</h3><div id="cTech"></div></div>
      <div class="card wide"><h3>Monthly charges distribution: churned vs retained</h3><div id="cCharges"></div></div>
    </section>
  </main>
</div>
<script>__PLOTLY_JS__</script>
<script>
const D = __DATA_JS__;
const CATS = D.cats, N = D.n;
const FIELDS = {contract:CATS.contract, internet:CATS.internet,
                payment:CATS.payment, senior:["No","Yes"]};
// filter state: field -> Set of allowed category indices (empty Set = no filter)
const state = {contract:new Set(), internet:new Set(), payment:new Set(),
               senior:new Set(), tmin:0, tmax:72};

function buildSlicers(){
  document.querySelectorAll(".slicer[data-field]").forEach(box=>{
    const field = box.dataset.field, wrap = box.querySelector(".chips");
    FIELDS[field].forEach((label, idx)=>{
      const c = document.createElement("span");
      c.className = "chip on"; c.textContent = label;
      c.onclick = ()=>{
        c.classList.toggle("on");
        const on = [...wrap.querySelectorAll(".chip.on")].map(el=>[...wrap.children].indexOf(el));
        state[field] = new Set(on.length === FIELDS[field].length ? [] : on);
        update();
      };
      wrap.appendChild(c);
    });
    // all chips start on -> no filter
  });
  const tmin = document.getElementById("tmin"), tmax = document.getElementById("tmax");
  const sync = ()=>{
    let a = +tmin.value, b = +tmax.value;
    if (a > b) { [a,b] = [b,a]; }
    state.tmin = a; state.tmax = b;
    document.getElementById("tminLab").textContent = a;
    document.getElementById("tmaxLab").textContent = b;
    update();
  };
  tmin.oninput = sync; tmax.oninput = sync;
  document.getElementById("clear").onclick = ()=>{
    state.contract.clear(); state.internet.clear(); state.payment.clear(); state.senior.clear();
    state.tmin = 0; state.tmax = 72; tmin.value = 0; tmax.value = 72;
    document.getElementById("tminLab").textContent = 0;
    document.getElementById("tmaxLab").textContent = 72;
    document.querySelectorAll(".chip").forEach(c=>c.classList.add("on"));
    update();
  };
}

const pass = i =>
  (!state.contract.size || state.contract.has(D.contract[i])) &&
  (!state.internet.size || state.internet.has(D.internet[i])) &&
  (!state.payment.size  || state.payment.has(D.payment[i])) &&
  (!state.senior.size   || state.senior.has(D.senior[i])) &&
  D.tenure[i] >= state.tmin && D.tenure[i] <= state.tmax;

const LAY = {margin:{t:8,r:16,b:40,l:52}, font:{size:11.5,color:"#252423"},
             paper_bgcolor:"#fff", plot_bgcolor:"#fff",
             xaxis:{gridcolor:"#edebe9"}, yaxis:{gridcolor:"#edebe9"}};
const CFG = {displayModeBar:false, responsive:true};
const fmt$ = v => "$" + Math.round(v).toLocaleString("en-US");

function rateBy(fieldArr, labels, idx){
  const tot = labels.map(()=>0), ch = labels.map(()=>0);
  for (let i=0;i<N;i++){ if(!pass(i)) continue;
    tot[fieldArr[i]]++; ch[fieldArr[i]] += D.churn[i]; }
  const rate = tot.map((t,k)=> t ? ch[k]/t*100 : null);
  return {x:labels, y:rate, tot};
}

function update(){
  let n=0, ch=0, rev=0, ten=0;
  const idx=[];
  for (let i=0;i<N;i++){ if(!pass(i)) continue;
    idx.push(i); n++; ch+=D.churn[i]; rev+=D.churn[i]?D.monthly[i]:0; ten+=D.tenure[i]; }
  document.getElementById("kN").textContent = n.toLocaleString("en-US");
  document.getElementById("kRate").textContent = n ? (ch/n*100).toFixed(1)+"%" : "-";
  document.getElementById("kRev").textContent = fmt$(rev);
  document.getElementById("kTen").textContent = n ? (ten/n).toFixed(1) : "-";
  document.getElementById("counter").textContent =
    "Showing " + n.toLocaleString("en-US") + " of " + N.toLocaleString("en-US") + " customers";

  Plotly.react("cDonut", [{type:"pie", hole:.58, labels:["Retained","Churned"],
    values:[n-ch,ch], marker:{colors:["#0f6cbd","#d13438"]},
    textinfo:"label+percent", hoverinfo:"label+value+percent", sort:false}],
    {...LAY, showlegend:false, margin:{t:8,r:8,b:8,l:8}, height:250}, CFG);

  const bins = ["0-6","7-12","13-18","19-24","25-30","31-36","37-42","43-48","49-54","55-60","61-66","67-72"];
  const bt = bins.map(()=>0), bc = bins.map(()=>0);
  for (const i of idx){ const b = Math.min(11, Math.floor(D.tenure[i]/6));
    bt[b]++; bc[b] += D.churn[i]; }
  Plotly.react("cTenure", [{type:"scatter", mode:"lines+markers", x:bins,
    y:bt.map((t,k)=> t ? +(bc[k]/t*100).toFixed(1) : null),
    line:{color:"#d13438",width:2.5}, marker:{size:6},
    hovertemplate:"%{x} months<br>churn rate %{y}%<extra></extra>"}],
    {...LAY, height:250, yaxis:{...LAY.yaxis, title:"churn %"},
     xaxis:{...LAY.xaxis, title:"tenure (months)"}}, CFG);

  const bar = (id, fieldArr, labels, color)=>{
    const r = rateBy(fieldArr, labels);
    const vals = r.y.filter(v=> v!==null);
    const ymax = vals.length ? Math.min(100, Math.max(...vals)*1.25) : 100;
    Plotly.react(id, [{type:"bar", x:r.x,
      y:r.y.map(v=> v===null ? null : +v.toFixed(1)),
      marker:{color}, text:r.y.map(v=> v===null ? "no data" : v.toFixed(1)+"%"),
      textposition:"outside", cliponaxis:false,
      hovertemplate:"%{x}<br>churn rate %{y:.1f}%<extra></extra>"}],
      {...LAY, height:250, yaxis:{...LAY.yaxis, title:"churn %", range:[0,ymax]}}, CFG);
  };
  bar("cContract", D.contract, CATS.contract, "#0f6cbd");
  bar("cInternet", D.internet, CATS.internet, "#8764b8");
  bar("cPayment",  D.payment,  CATS.payment,  "#038387");
  bar("cTech",     D.techsupport, CATS.techsupport, "#ca5010");

  const chgC = idx.filter(i=>D.churn[i]).map(i=>D.monthly[i]);
  const chgR = idx.filter(i=>!D.churn[i]).map(i=>D.monthly[i]);
  Plotly.react("cCharges", [
    {type:"histogram", x:chgR, name:"Retained", marker:{color:"#0f6cbd"},
     opacity:.65, histnorm:"percent", xbins:{start:15,end:125,size:5}},
    {type:"histogram", x:chgC, name:"Churned", marker:{color:"#d13438"},
     opacity:.65, histnorm:"percent", xbins:{start:15,end:125,size:5}}],
    {...LAY, height:280, barmode:"overlay",
     legend:{orientation:"h", y:1.12},
     xaxis:{...LAY.xaxis, title:"monthly charges ($)"},
     yaxis:{...LAY.yaxis, title:"% of group"}}, CFG);
}

buildSlicers();
update();
</script>
</body>
</html>
"""

out = TEMPLATE.replace("__PLOTLY_JS__", plotly_js).replace("__DATA_JS__", DATA_JS)
(BASE / "dashboard_v2.html").write_text(out, encoding="utf-8")
print("dashboard_v2.html bytes:", len(out.encode()))
