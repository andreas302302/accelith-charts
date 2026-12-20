"""Tagespost 2026-12-20: the "Santa Claus rally" window, S&P 500, 1970/71 to 2025/26.

Data: S&P 500 price index (^GSPC), daily closes via Yahoo Finance, mirrored in data/yahoo/spx.csv.
Window (Stock Trader's Almanac definition): last five trading days of December plus the first
two trading days of January. Return = close of the 2nd January trading day / close of the
trading day before the window (6th-to-last December trading day) - 1. Price only, no dividends.
Output: posts/2026-12/2026-12-20-santa_rally.png
Usage: python charts/tagespost/2026-12-20-santa_rally.py [4x5]
Default 16:9 (X, Threads, Bluesky, Substack, LinkedIn); 4x5 for Instagram (..._4x5.png).
"""
import os, sys, shutil, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import pandas as pd
import matplotlib.pyplot as plt
from accelith_style import canvas, save, GOLD, MUTED, WHITE, NAVY, STEEL, SERIF
from data import yahoo

px = yahoo("spx")
close = px["Close"] if isinstance(px, pd.DataFrame) else px
close.index = pd.to_datetime(close.index)

rows = []
for y in range(1970, 2026):
    dec = close[(close.index.year == y) & (close.index.month == 12)]
    jan = close[(close.index.year == y + 1) & (close.index.month == 1)]
    assert len(dec) >= 6 and len(jan) >= 2, y
    rows.append((y, dec.index[-6].date(), jan.index[1].date(), jan.iloc[1] / dec.iloc[-6] - 1))
r = pd.DataFrame(rows, columns=["year", "base", "end", "ret"]).set_index("year")["ret"]
assert len(r) == 56

up = int((r > 0).sum())
print(r.round(4).to_string())
print(f"Windows: {len(r)}  up: {up}  down: {len(r) - up}")
print(f"Mean: {r.mean()*100:.2f}%  median: {r.median()*100:.2f}%")
print("Last three:", (r.tail(3) * 100).round(2).to_dict())
print("Last date in data:", close.index[-1].date())

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = f"The S&P 500 rose in {up} of {len(r)} \u201cSanta Claus rally\u201d windows"
SUB = ("Price change over the last 5 trading days of December and the first 2 of January, "
       "in %, 1970/71 to 2025/26")
SRC = (f"Source: S&P 500 price index via Yahoo Finance, data through {close.index[-1]:%b %d, %Y}. "
       "Price only, excludes dividends. Before taxes and costs.")
NOTE1 = f"Rose in {up} windows, fell in {len(r) - up}; average {r.mean()*100:+.1f}%"
NOTE2 = "Fell in each of the last three: 2023/24, 2024/25, 2025/26"

years = r.index.values
vals = r.values * 100
colors = [GOLD if v > 0 else MUTED for v in vals]
last = vals[-1]


def draw(ax, fs):
    ax.bar(years, vals, color=colors, width=0.75, zorder=2)
    ax.axhline(0, color=STEEL, lw=1)
    ax.set_xlim(1968.5, 2026.5)
    ax.set_ylim(-5, 11.5)
    ax.set_yticks([-3, 0, 3, 6, 9])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.set_xticks([1970, 1980, 1990, 2000, 2010, 2025])
    ax.annotate(f"2025/26: {last:+.1f}%", (years[-1], last), xytext=(12, -22),
                textcoords="offset points", color=MUTED, fontsize=fs, ha="left",
                annotation_clip=False)


if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    draw(ax, 15)
    ax.text(0.01, 0.99, NOTE1, transform=ax.transAxes, color=GOLD, fontsize=16, va="top")
    ax.text(0.01, 0.93, NOTE2, transform=ax.transAxes, color=MUTED, fontsize=16, va="top")
    name = "2026-12-20-santa_rally.png"
else:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 28)), fontsize=34, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.80, "\n".join(textwrap.wrap(SUB, 58)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.735, NOTE1, fontsize=17, color=GOLD, va="top")
    fig.text(0.08, 0.705, NOTE2, fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=14, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.13, right=0.84, top=0.65, bottom=0.08)
    draw(ax, 14)
    name = "2026-12-20-santa_rally_4x5.png"

path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
