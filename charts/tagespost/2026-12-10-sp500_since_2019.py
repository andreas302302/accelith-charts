"""Tagespost 2026-12-10: S&P 500 total return 2019-2025 vs. the long-run average since 1928.

Data: Aswath Damodaran, Historical Returns on Stocks, Bonds and Bills (histretSP.xls,
updated January 2026), column "S&P 500 (includes dividends)", mirrored in data/damodaran.
Averages are geometric (compound annual growth rates).
Output: posts/2026-12/2026-12-10-sp500_since_2019.png
Usage: python charts/tagespost/2026-12-10-sp500_since_2019.py [4x5]
Default 16:9 (X, Threads, Bluesky, Substack); 4x5 for Instagram (..._4x5.png).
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


def cagr(a, b):
    x = r.loc[a:b]
    return np.prod(1 + x) ** (1 / len(x)) - 1


recent = cagr(2019, 2025)
longrun = cagr(1928, 2025)
win7 = pd.Series({y: cagr(y, y + 6) for y in range(1928, 2020)})
print("Annual returns 2019-2025 (%):", (r.loc[2019:2025] * 100).round(2).to_dict())
print(f"Geometric average 2019-2025: {recent*100:.2f}%  (growth factor {np.prod(1 + r.loc[2019:2025]):.3f})")
print(f"Geometric average 1928-2025: {longrun*100:.2f}%")
alt = r.copy(); alt.loc[2025] = 0.1778  # 2025 as shown on the HTML page (17.78%), robustness check
print(f"With 2025 = 17.78% (HTML page): 2019-2025 {(np.prod(1 + alt.loc[2019:2025]) ** (1 / 7) - 1)*100:.2f}%, "
      f"1928-2025 {(np.prod(1 + alt) ** (1 / 98) - 1)*100:.2f}%")
print(f"All {len(win7)} rolling 7-year periods 1928-1934 ... 2019-2025: min {win7.min()*100:.2f}% ({win7.idxmin()}-{win7.idxmin()+6}), "
      f"max {win7.max()*100:.2f}% ({win7.idxmax()}-{win7.idxmax()+6})")

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = "A strong seven-year stretch vs. the long-run average"
SUB = "S&P 500 total return with dividends reinvested, by calendar year, in %"
SRC = ("Source: Aswath Damodaran, Historical Returns on Stocks, Bonds and Bills, updated Jan 2026. "
       "Averages are compound annual rates. Nominal, before inflation, taxes and costs.")
NOTE1 = f"2019 to 2025: {recent*100:.1f}% a year"
NOTE2 = f"1928 to 2025: {longrun*100:.1f}% a year"
NOTE3 = (f"All {len(win7)} seven-year stretches since 1928 ranged from "
         f"{win7.min()*100:.1f}% to +{win7.max()*100:.1f}% a year")

years = list(range(2019, 2026))
vals = r.loc[2019:2025].values * 100


def draw(ax, fs, top=40):
    ax.bar(years, vals, color=GOLD, width=0.62, zorder=2)
    ax.axhline(longrun * 100, color=MUTED, lw=2.5, ls="--", zorder=3)
    ax.axhline(0, color=STEEL, lw=1)
    v22 = vals[years.index(2022)]
    ax.text(2022, v22 - 1.2, f"{v22:.1f}%", ha="center", va="top", color=WHITE, fontsize=fs)
    ax.annotate(f"{longrun*100:.1f}%\nlong-run\naverage", (2025.4, longrun * 100), xytext=(12, 0),
                textcoords="offset points", va="center", color=MUTED, fontsize=fs + 1,
                annotation_clip=False)
    ax.set_xticks(years)
    ax.set_xlim(2018.4, 2025.4)
    ax.set_ylim(-25, top)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")


if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    draw(ax, 15, top=55)
    ax.set_yticks([-20, -10, 0, 10, 20, 30, 40])
    ax.text(0.02, 0.99, NOTE1, transform=ax.transAxes, color=GOLD, fontsize=17, va="top")
    ax.text(0.02, 0.925, NOTE2, transform=ax.transAxes, color=MUTED, fontsize=17, va="top")
    ax.text(0.02, 0.86, NOTE3, transform=ax.transAxes, color=MUTED, fontsize=14, va="top")
    name = "2026-12-10-sp500_since_2019.png"
else:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 30)), fontsize=34, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.81, "\n".join(textwrap.wrap(SUB, 58)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.745, NOTE1, fontsize=18, color=GOLD, va="top")
    fig.text(0.08, 0.715, NOTE2, fontsize=18, color=MUTED, va="top")
    fig.text(0.08, 0.685, "\n".join(textwrap.wrap(NOTE3, 62)), fontsize=15, color=MUTED, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=14, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.13, right=0.80, top=0.61, bottom=0.08)
    draw(ax, 13)
    name = "2026-12-10-sp500_since_2019_4x5.png"

path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
