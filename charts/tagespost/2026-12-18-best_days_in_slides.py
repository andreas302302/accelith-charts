"""Tagespost 2026-12-18: the S&P 500's 50 best days since 1970 and where the index stood.

Data: Yahoo Finance ^GSPC daily close (price index, no dividends), mirrored in data/yahoo/spx.csv.
Daily return = close / previous close - 1. Distance from record = previous close / highest
close so far - 1 (running maximum from the first observation, Jan 2, 1970), i.e. where the
index stood going into the day. The 50 days with the largest daily gains are marked.
Output: posts/2026-12/2026-12-18-best_days_in_slides.png (16:9) and ..._4x5.png
Usage: python charts/tagespost/2026-12-18-best_days_in_slides.py [4x5]
"""
import os, sys, shutil, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from accelith_style import canvas, save, GOLD, MUTED, WHITE, NAVY, STEEL, SERIF
from data import yahoo

c = yahoo("spx")["Close"].dropna()
rec = c.cummax()
dd = (c / rec - 1) * 100                 # distance from record at the close
r = c.pct_change() * 100
dd_prev = dd.shift(1)                    # distance from record going into the day
df = pd.DataFrame({"r": r, "dd_prev": dd_prev}).dropna()
best = df.sort_values("r", ascending=False).head(50)
n10 = int((best.dd_prev <= -10).sum())
share_all = (df.dd_prev <= -10).mean() * 100
start, end = c.index[0], c.index[-1]
last = c.index[-1]

print(f"Period {start:%Y-%m-%d} to {end:%Y-%m-%d}, {len(df)} daily returns")
print(f"Last day {last:%Y-%m-%d}: close {c.iloc[-1]:.2f}, change {r.iloc[-1]:+.2f}%, "
      f"record {rec.iloc[-1]:.2f} on {c.idxmax():%Y-%m-%d}, distance at close {dd.iloc[-1]:.2f}%, "
      f"going into the day {dd_prev.iloc[-1]:.2f}%")
print(f"Low close in current slide: {c.loc['2026-10-06':].min():.2f} on {c.loc['2026-10-06':].idxmin():%Y-%m-%d}, "
      f"{dd.loc['2026-10-06':].min():.2f}%")
print(f"50 best days: {n10} began at least 10% below a record; smallest gain {best.r.min():.2f}%")
print(f"Share of all days beginning at least 10% below a record: {share_all:.1f}%")
print("Best day not in a slide of 10%+:", best[best.dd_prev > -10].round(2).to_string())
print("Rank of last day since 1970:", int((df.r > df.r.iloc[-1]).sum()) + 1)

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = f"{n10} of the 50 best days came in a slide"
SUB = "S&P 500, distance from its record close in %, and the 50 largest one-day gains since 1970"
SRC = (f"Source: Yahoo Finance (^GSPC), daily closes, {start:%b %-d, %Y} to {end:%b %-d, %Y}. "
       "Price index without dividends. Slide = at least 10% below the record close going into the day.")
NOTE = f"Gold dots: the 50 best days, each a gain of {best.r.min():.1f}% or more. Dashed line: 10% below the record."


def draw(ax, fs):
    ax.fill_between(dd.index, dd.values, 0, color=MUTED, alpha=0.18, lw=0)
    ax.plot(dd.index, dd.values, color=MUTED, lw=1.4)
    ax.axhline(-10, color=STEEL, lw=1, ls="--")
    ax.scatter(best.index, best.dd_prev, color=GOLD, s=46, zorder=3, edgecolor=NAVY, lw=0.6)
    ax.set_xlim(start, end)
    ax.set_ylim(-62, 4)
    ax.set_yticks([0, -10, -20, -30, -40, -50, -60])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.xaxis.set_major_locator(mdates.YearLocator(10, month=1, day=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.scatter([dd.index[-1]], [dd.iloc[-1]], color=WHITE, s=50, zorder=4)
    ax.annotate(f"{dd.iloc[-1]:.1f}%\n{end:%b %-d, %Y}", (dd.index[-1], dd.iloc[-1]), xytext=(14, 0),
                textcoords="offset points", va="center", color=WHITE, fontsize=fs, annotation_clip=False)


if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    draw(ax, 16)
    fig.text(0.06, 0.785, NOTE, color=GOLD, fontsize=15, va="top")
    name = "2026-12-18-best_days_in_slides.png"
else:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 26)), fontsize=36, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.81, "\n".join(textwrap.wrap(SUB, 58)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.735, "\n".join(textwrap.wrap(NOTE, 62)), fontsize=16, color=GOLD, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=14, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.13, right=0.78, top=0.66, bottom=0.08)
    draw(ax, 15)
    name = "2026-12-18-best_days_in_slides_4x5.png"

path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
