"""Build site/savings.html: what $100 a month became over 30 years in stocks, bonds,
a savings account and cash, after inflation. Interactive chart for the accelith.com
homepage (embedded as iframe, served by GitHub Pages), styled like the Meridian and
Gravity track records.

Data: Aswath Damodaran, NYU Stern, data/damodaran/histretSP.xls, sheet "Returns by year"
(real annual returns of the S&P 500 incl. dividends, 3-month T-bills, 10-year T-bonds,
and US CPI inflation). $1,200 per year in today's dollars, invested at the start of each
year, returns reinvested, before taxes and costs. The window always covers the latest
30 full years in the file.

Run: python charts/build_savings_page.py  (also runs in the GitHub Action "Data sync")
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import pandas as pd
from data import damodaran_path

YEARS, YEARLY = 30, 1200
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "site", "savings.html")

raw = pd.read_excel(damodaran_path("histretSP.xls"), "Returns by year", header=None)
rows = raw.iloc[20:].copy()
rows = rows[pd.to_numeric(rows[0], errors="coerce").notna()]
rows.index = rows[0].astype(int)
END = int(rows.index.max())
START = END - YEARS + 1
real = pd.DataFrame({
    "stocks": rows[21].astype(float),               # S&P 500 incl. dividends, real
    "bonds": rows[24].astype(float),                # 10-year US Treasury, real
    "savings": rows[23].astype(float),              # 3-month T-bill, real
    "cash": 1 / (1 + rows[20].astype(float)) - 1,   # no interest
}).loc[START:END]
assert len(real) == YEARS and not real.isna().any().any(), "incomplete Damodaran data"

series = {}
for col in real:
    w, vals = 0.0, []
    for r in real[col]:
        w = (w + YEARLY) * (1 + r)
        vals.append(round(w))
    series[col] = vals
labels = list(range(START, END + 1))
saved = YEARLY * YEARS
lost = saved - series["cash"][-1]

for k, v in series.items():
    print(f"{k}: ${v[-1]:,}")
print(f"saved ${saved:,}, lost to inflation ${lost:,} ({lost / saved:.0%})")

fmt = lambda v: f"${v:,.0f}"
data_js = json.dumps({"labels": labels, **series})

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Accelith · What $100 a month became over {YEARS} years</title>
<style>
@font-face{{font-family:'DM Sans';font-style:normal;font-weight:400;font-display:swap;src:url('assets/dm-sans-latin-400-normal.woff2') format('woff2');}}
@font-face{{font-family:'DM Sans';font-style:normal;font-weight:500;font-display:swap;src:url('assets/dm-sans-latin-500-normal.woff2') format('woff2');}}
@font-face{{font-family:'DM Sans';font-style:normal;font-weight:600;font-display:swap;src:url('assets/dm-sans-latin-600-normal.woff2') format('woff2');}}
:root{{--navy:#0D1F3C;--steel:#5A7099;--muted:#9AACBE;--bord:#e8e4dc;--bg:#f6f4ef;--neg:#B03020;}}
*{{box-sizing:border-box;}}
body{{margin:0;background:var(--bg);font-family:'DM Sans',system-ui,-apple-system,sans-serif;color:var(--navy);}}
.sav{{margin:0;padding:4px 0 0;}}
.sav .lbl{{font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:var(--steel);margin:8px 0 10px;}}
.sav .intro{{font-size:15px;color:var(--navy);margin:0 0 18px;line-height:1.5;}}
.sav .pills{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:34px;}}
.sav .pill{{flex:1 1 150px;min-width:130px;padding:14px 16px;border:1px solid var(--bord);border-radius:4px;background:transparent;}}
.sav .pill .pl{{font-size:10px;letter-spacing:.08em;text-transform:uppercase;color:var(--steel);margin-bottom:8px;}}
.sav .pill .pv{{font-size:18px;font-weight:600;color:var(--navy);font-variant-numeric:tabular-nums;line-height:1;}}
.sav .pill .ps{{font-size:11px;color:var(--neg);margin-top:5px;font-variant-numeric:tabular-nums;}}
.sav .cap{{font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:var(--steel);margin-bottom:10px;}}
.sav .chartbox{{position:relative;height:380px;margin-bottom:14px;}}
.sav .legend{{display:flex;gap:24px;flex-wrap:wrap;justify-content:center;margin-bottom:26px;}}
.sav .legend div{{display:flex;align-items:center;gap:7px;font-size:11px;color:var(--steel);}}
.sav .disc{{font-size:11px;color:var(--muted);line-height:1.6;padding-top:14px;}}
@media (max-width:600px){{.sav .chartbox{{height:300px;}}.sav .intro{{font-size:14px;}}}}
</style>
</head>
<body>
<div class="sav">
  <div class="lbl">What $100 a month became over {YEARS} years · after inflation, in today's dollars · US data, {START} to {END}</div>
  <p class="intro">$100 a month for {YEARS} years adds up to {fmt(saved)} saved. Its value today, after inflation:</p>
  <div class="pills">
    <div class="pill"><div class="pl">Stocks</div><div class="pv">{fmt(series["stocks"][-1])}</div></div>
    <div class="pill"><div class="pl">Bonds</div><div class="pv">{fmt(series["bonds"][-1])}</div></div>
    <div class="pill"><div class="pl">Savings account</div><div class="pv">{fmt(series["savings"][-1])}</div></div>
    <div class="pill"><div class="pl">Cash</div><div class="pv">{fmt(series["cash"][-1])}</div><div class="ps">{fmt(lost)} ({lost / saved:.0%}) lost to inflation</div></div>
  </div>
  <div class="cap">Value of the savings plan at year end</div>
  <div class="chartbox"><canvas id="c" aria-label="Line chart: value of $100 a month over {YEARS} years in stocks, bonds, a savings account and cash, after inflation" role="img"></canvas></div>
  <div class="legend" id="lg"></div>
  <div class="disc">Monthly saving of $100 in today's dollars, invested at the start of each year, returns reinvested, before taxes and costs. Annual data from Aswath Damodaran, NYU Stern: S&amp;P 500 including dividends, 3-month US Treasury bills, 10-year US Treasury bonds and US consumer prices. Past performance is not a reliable indicator of future results. Not investment advice.</div>
</div>
<script src="assets/chart.umd.min.js"></script>
<script>
document.fonts.ready.then(function(){{
  Chart.defaults.font.family="'DM Sans',system-ui,sans-serif";
  var NAVY="#0D1F3C",STEEL="#5A7099",MUTED="#9AACBE",BORD="#e8e4dc";
  var d={data_js};
  var sets=[
    {{key:"stocks",label:"Stocks (S&P 500)",color:NAVY,width:2.2,dash:[]}},
    {{key:"bonds",label:"Bonds (10-year Treasury)",color:STEEL,width:1.6,dash:[6,3]}},
    {{key:"savings",label:"Savings account (3-month T-bill)",color:STEEL,width:1.6,dash:[1.5,2.5]}},
    {{key:"cash",label:"Cash",color:MUTED,width:1.6,dash:[4,2,1,2]}}
  ];
  var usd=function(v){{return "$"+Math.round(v).toLocaleString("en-US");}};
  var k=function(v){{return v===0?"$0":"$"+Math.round(v/1000)+"K";}};
  new Chart(document.getElementById("c"),{{
    type:"line",
    data:{{labels:d.labels,datasets:sets.map(function(s){{return {{label:s.label,data:d[s.key],borderColor:s.color,borderWidth:s.width,borderDash:s.dash,pointRadius:0,pointHoverRadius:3,pointBackgroundColor:s.color,tension:0}};}})}},
    options:{{
      responsive:true,maintainAspectRatio:false,animation:false,
      interaction:{{mode:"index",intersect:false}},
      plugins:{{legend:{{display:false}},tooltip:{{backgroundColor:"#fff",titleColor:NAVY,bodyColor:NAVY,borderColor:BORD,borderWidth:1,padding:10,
        titleFont:{{family:"DM Sans",size:11}},bodyFont:{{family:"DM Sans",size:11}},
        callbacks:{{title:function(i){{return "End of "+i[0].label;}},label:function(c){{return " "+c.dataset.label+": "+usd(c.parsed.y);}}}}}}}},
      scales:{{
        x:{{grid:{{display:false}},border:{{color:BORD}},ticks:{{color:STEEL,font:{{family:"DM Sans",size:10}},maxRotation:0,autoSkip:true,maxTicksLimit:8}}}},
        y:{{beginAtZero:true,grid:{{color:BORD}},border:{{display:false}},ticks:{{color:STEEL,font:{{family:"DM Sans",size:10}},callback:k}}}}
      }}
    }}
  }});
  var lg=document.getElementById("lg");
  sets.forEach(function(s){{
    var el=document.createElement("div");
    var dash=s.dash.length?"border-top:"+s.width+"px dashed "+s.color:"border-top:"+s.width+"px solid "+s.color;
    if(s.key==="savings")dash="border-top:"+s.width+"px dotted "+s.color;
    el.innerHTML='<span style="display:inline-block;width:22px;'+dash+'"></span>'+s.label;
    lg.appendChild(el);
  }});
}});
</script>
</body>
</html>
"""
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    f.write(html)
print(OUT)
