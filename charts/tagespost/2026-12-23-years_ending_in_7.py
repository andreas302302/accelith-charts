"""Tagespost 2026-12-23: S&P 500 total return in years ending in 7, 1937 to 2017.

Data: Aswath Damodaran, Historical Returns on Stocks, Bonds and Bills (histretSP.xls,
updated January 2026), column "S&P 500 (includes dividends)", mirrored in data/damodaran.
Counts calendar years ending in 7 (1937 ... 2017) with a positive total return and compares
with all calendar years 1928-2025.
Output: posts/2026-12/2026-12-23-years_ending_in_7.png
Usage: python charts/tagespost/2026-12-23-years_ending_in_7.py [4x5]
Default 16:9 (X, Threads, Bluesky, Substack, LinkedIn); 4x5 for Instagram (..._4x5.png).
"""
import os, sys, shutil, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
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

s7 = r[r.index % 10 == 7]
up7, n7 = int((s7 > 0).sum()), len(s7)
up_all, n_all = int((r > 0).sum()), len(r)
print("Years ending in 7 (%):", (s7 * 100).round(2).to_dict())
print(f"Positive: {up7} of {n7} ({up7/n7*100:.1f}%); all years: {up_all} of {n_all} ({up_all/n_all*100:.1f}%)")
print(f"Mean of years ending in 7: {s7.mean()*100:.2f}%, median {s7.median()*100:.2f}%; mean all years {r.mean()*100:.2f}%")

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = f"The S&P 500 rose in {up7} of {n7} years ending in 7"
SUB = "S&P 500 total return with dividends, calendar years 1937 to 2017, in %"
SRC = ("Source: Aswath Damodaran, Historical Returns on Stocks, Bonds and Bills, updated Jan 2026, "
       "data 1928 to 2025. Nominal, before inflation, taxes and costs.")
NOTE = f"All calendar years 1928 to 2025: {up_all} of {n_all} up"

labels = [str(y) for y in s7.index]
vals = s7.values * 100


def draw(ax, fs):
    x = range(len(vals))
    ax.bar(x, vals, color=GOLD, width=0.62, zorder=2)
    ax.axhline(0, color=STEEL, lw=1)
    for i, v in zip(x, vals):
        ax.text(i, v + (1.5 if v >= 0 else -1.5), f"{v:+.1f}%", ha="center",
                va="bottom" if v >= 0 else "top", color=WHITE, fontsize=fs)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylim(-45, 52)
    ax.set_yticks([-40, -20, 0, 20, 40])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")


if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    plt.subplots_adjust(left=0.08, right=0.94, top=0.76, bottom=0.11)
    draw(ax, 15)
    ax.spines["bottom"].set_visible(False)
    ax.text(0.01, 0.98, NOTE, transform=ax.transAxes, color=MUTED, fontsize=16, va="top")
    name = "2026-12-23-years_ending_in_7.png"
else:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 28)), fontsize=34, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.80, "\n".join(textwrap.wrap(SUB, 60)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.745, NOTE, fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=13, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.13, right=0.95, top=0.68, bottom=0.08)
    draw(ax, 12)
    ax.tick_params(axis="x", labelrotation=0, labelsize=12)
    name = "2026-12-23-years_ending_in_7_4x5.png"

path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
