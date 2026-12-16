"""Tagespost 2026-12-16: how rarely the S&P 500 delivers an "average" year.

Data: Aswath Damodaran, Historical Returns on Stocks, Bonds and Bills (histretSP.xls,
updated January 2026), column "S&P 500 (includes dividends)", mirrored in data/damodaran.
Counts calendar years 1928-2025 with a total return between 8% and 12% (inclusive),
the band around the long-run compound average of about 10% a year.
Output: posts/2026-12/2026-12-16-average_year_rare.png
Usage: python charts/tagespost/2026-12-16-average_year_rare.py [4x5]
Default 16:9 (X, Threads, Bluesky, Substack, LinkedIn); 4x5 for Instagram (..._4x5.png).
"""
import os, sys, shutil, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from accelith_style import canvas, save, GOLD, MUTED, WHITE, NAVY, STEEL, SERIF
from data import damodaran_path

raw = pd.read_excel(damodaran_path("histretSP.xls"), sheet_name="Returns by year", header=None)
hdr = raw.index[raw[0].astype(str).str.strip() == "Year"][0]
assert str(raw.iloc[hdr, 1]).startswith("S&P 500 (includes dividends)")
rows = raw.iloc[hdr + 1:]
rows = rows[pd.to_numeric(rows[0], errors="coerce").notna()]
r = pd.Series(rows[1].astype(float).values, index=rows[0].astype(int).values)
r = r[r.index <= 2025]
assert r.index[0] == 1928 and r.index[-1] == 2025 and len(r) == 98

LO, HI = 0.08, 0.12
band = r[(r >= LO) & (r <= HI)]
geo = np.prod(1 + r) ** (1 / len(r)) - 1
arith = r.mean()
neg = int((r < 0).sum())
over20 = int((r > 0.20).sum())
print("Years in 8%-12% band:", (band * 100).round(2).to_dict())
print(f"Count in band: {len(band)} of {len(r)}")
print(f"Compound average 1928-2025: {geo*100:.2f}%   arithmetic: {arith*100:.2f}%")
print(f"Losing years: {neg}   years above +20%: {over20}")
alt = r.copy(); alt.loc[2025] = 0.1778  # 2025 as shown on the HTML page, robustness check
print(f"With 2025 = 17.78%: band count {int(((alt >= LO) & (alt <= HI)).sum())}, "
      f"compound {(np.prod(1 + alt) ** (1 / 98) - 1)*100:.2f}%")

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = f"Only {len(band)} of {len(r)} years landed near the average"
SUB = "S&P 500 total return with dividends, by calendar year, 1928 to 2025, in %"
SRC = ("Source: Aswath Damodaran, Historical Returns on Stocks, Bonds and Bills, updated Jan 2026, "
       "data through 2025. Nominal, before inflation, taxes and costs.")
NOTE1 = f"Between 8% and 12%: {', '.join(str(y) for y in band.index)}"
NOTE2 = f"Long-run average: {geo*100:.1f}% a year (compound)"
NOTE3 = f"{neg} losing years, {over20} years above +20%"

years = r.index.values
vals = r.values * 100
inband = (r >= LO) & (r <= HI)
colors = [GOLD if b else MUTED for b in inband]


def draw(ax, fs, top=60):
    ax.axhspan(LO * 100, HI * 100, color=GOLD, alpha=0.25, lw=0, zorder=1)
    ax.bar(years, vals, color=colors, width=0.75, zorder=2)
    ax.axhline(0, color=STEEL, lw=1)
    for y, v in band.items():
        ax.text(y, v * 100 + 2.5, str(y), ha="center", va="bottom", color=GOLD,
                fontsize=fs, rotation=90)
    ax.set_xlim(1926, 2027)
    ax.set_ylim(-50, top)
    ax.set_yticks([-40, -20, 0, 20, 40, 60])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.set_xticks([1930, 1950, 1970, 1990, 2010, 2025])


if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    draw(ax, 13, top=88)
    ax.annotate("8% to 12%", (2025.6, 10), xytext=(14, 0), textcoords="offset points",
                va="center", color=GOLD, fontsize=16, annotation_clip=False)
    ax.text(0.01, 0.99, NOTE1, transform=ax.transAxes, color=GOLD, fontsize=16, va="top")
    ax.text(0.01, 0.93, NOTE2, transform=ax.transAxes, color=MUTED, fontsize=16, va="top")
    ax.text(0.01, 0.87, NOTE3, transform=ax.transAxes, color=MUTED, fontsize=16, va="top")
    name = "2026-12-16-average_year_rare.png"
else:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 28)), fontsize=34, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.81, "\n".join(textwrap.wrap(SUB, 58)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.745, NOTE1, fontsize=17, color=GOLD, va="top")
    fig.text(0.08, 0.715, NOTE2, fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.685, NOTE3, fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=14, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.13, right=0.84, top=0.63, bottom=0.08)
    draw(ax, 12)
    ax.annotate("8% to\n12%", (2026.5, 10), xytext=(10, 0), textcoords="offset points",
                va="center", color=GOLD, fontsize=14, annotation_clip=False)
    name = "2026-12-16-average_year_rare_4x5.png"

path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
