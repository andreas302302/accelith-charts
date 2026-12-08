"""Tagespost 2026-12-08: equal-weighted vs cap-weighted S&P 500 ETF, $10,000 since May 2003.

Data: Yahoo Finance adjusted close (dividends reinvested) of RSP and SPY, mirrored in data/yahoo.
Output: posts/2026-12/2026-12-08-equal_vs_cap_weight.png
"""
import os, sys, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import pandas as pd
from accelith_style import canvas, save, GOLD, MUTED, WHITE
from data import yahoo

rsp = yahoo("rsp")["AdjClose"]
spy = yahoo("spy")["AdjClose"]
a = pd.concat([rsp, spy], axis=1, keys=["rsp", "spy"], sort=True).dropna()
start, end = a.index[0], a.index[-1]
growth = 10000 * a / a.iloc[0]
years = (end - start).days / 365.25
cagr = (a.iloc[-1] / a.iloc[0]) ** (1 / years) - 1
ye25 = a.loc[:"2025-12-31"].iloc[-1]
ytd = a.iloc[-1] / ye25 - 1
cal = a.resample("YE").last().pct_change().dropna()

print(f"Period {start:%Y-%m-%d} to {end:%Y-%m-%d}, {years:.2f} years")
print(f"$10,000 -> RSP ${growth['rsp'].iloc[-1]:,.0f}, SPY ${growth['spy'].iloc[-1]:,.0f}")
print(f"Annualized: RSP {cagr['rsp']*100:.2f}%, SPY {cagr['spy']*100:.2f}%")
print(f"2026 YTD (from {a.loc[:'2025-12-31'].index[-1]:%Y-%m-%d} close): RSP {ytd['rsp']*100:.2f}%, SPY {ytd['spy']*100:.2f}%, ratio {ytd['rsp']/ytd['spy']:.2f}")
print("Calendar-year returns 2023-2025 (%):")
print((cal.loc["2023":"2025"] * 100).round(1).assign(diff=lambda x: x.rsp - x.spy))

fig, ax = canvas(
    "Same 500 stocks, two weighting rules",
    "$10,000 invested in May 2003 in an equal-weighted and a cap-weighted S&P 500 ETF, dividends reinvested",
    f"Source: Yahoo Finance, adjusted close of RSP (equal weight) and SPY (cap weight), {start:%b %-d, %Y} to {end:%b %-d, %Y}. "
    "After fund expenses, before taxes and other costs.",
)
ax.plot(growth.index, growth["spy"], color=MUTED, lw=2.5)
ax.plot(growth.index, growth["rsp"], color=GOLD, lw=3)
ax.set_xlim(start, end)
ax.set_ylim(0, 140000)
ax.yaxis.set_major_formatter(lambda v, _: f"${v/1e3:.0f}K" if v else "$0")
for key, color, label, dy in (("rsp", GOLD, "equal weight", 22), ("spy", MUTED, "cap weight", -22)):
    s = growth[key]
    ax.scatter([s.index[-1]], [s.iloc[-1]], color=color, s=60, zorder=3)
    ax.annotate(f"${s.iloc[-1]/1e3:.0f}K\n{label}\n{cagr[key]*100:.1f}% a year", (s.index[-1], s.iloc[-1]),
                xytext=(14, dy * 2.2), textcoords="offset points", va="center", color=color,
                fontsize=16, annotation_clip=False)
ax.text(0.02, 0.93, f"2026 to {end:%b %-d}:  equal weight {ytd['rsp']*100:+.1f}%,  cap weight {ytd['spy']*100:+.1f}%",
        transform=ax.transAxes, color=WHITE, fontsize=16, va="top")
ax.text(0.02, 0.86, "2023 to 2025: cap weight ahead in each year",
        transform=ax.transAxes, color=MUTED, fontsize=15, va="top")

name = "2026-12-08-equal_vs_cap_weight.png"
path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
