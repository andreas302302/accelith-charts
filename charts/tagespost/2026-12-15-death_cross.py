"""Tagespost 2026-12-15: S&P 500 one year after each death cross since 1970.

Death cross: the 50-day simple average of daily closes falls below the 200-day average
(previous day at or above, current day below). Return: change of the price index from the
close on the cross day to the close 252 trading days later.
Data: Yahoo Finance ^GSPC daily close (price index, dividends excluded), data/yahoo/spx.csv.
Output: posts/2026-12/2026-12-15-death_cross.png
Usage: python charts/tagespost/2026-12-15-death_cross.py [4x5]
Default 16:9 (X, Threads, Bluesky, Substack, LinkedIn); 4x5 for Instagram (..._4x5.png).
"""
import os, sys, shutil, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from accelith_style import canvas, save, GOLD, MUTED, WHITE, NAVY, STEEL, SERIF
from data import yahoo

s = yahoo("spx")["Close"].loc[:"2026-12-14"]
end = s.index[-1]
m50 = s.rolling(50).mean()
m200 = s.rolling(200).mean()
below = m50 < m200
valid = m200.notna() & m200.shift(1).notna()
cross = below & ~below.shift(1, fill_value=True) & valid

rows = []
for t in s.index[cross]:
    i = s.index.get_loc(t)
    r = s.iloc[i + 252] / s.iloc[i] - 1 if i + 252 < len(s) else np.nan
    rows.append(dict(date=t.date(), close=s.iloc[i], end=s.index[i + 252].date() if i + 252 < len(s) else None,
                     r1y=r * 100))
df = pd.DataFrame(rows)
print(df.round(2).to_string())
done = df.dropna(subset=["r1y"])
n, up = len(done), int((done["r1y"] > 0).sum())
print(f"Data {s.index[0]:%Y-%m-%d} to {end:%Y-%m-%d}, close {s.iloc[-1]:.2f}")
print(f"Death crosses: {len(df)}, with full year: {n}, higher one year later: {up}, lower: {n - up}")
print(f"Median {done['r1y'].median():.1f}%, mean {done['r1y'].mean():.1f}%")
print("Lower cases:", done[done['r1y'] <= 0][['date', 'r1y']].round(1).to_dict('records'))
gap = (m50.iloc[-1] / m200.iloc[-1] - 1) * 100
print(f"Now: 50-day {m50.iloc[-1]:.2f}, 200-day {m200.iloc[-1]:.2f}, gap {gap:.2f}%")
print(f"Gap 5 trading days earlier: {(m50.iloc[-6] / m200.iloc[-6] - 1) * 100:.2f}% ({s.index[-6]:%Y-%m-%d})")
print(f"Last death cross before now: {df['date'].iloc[-1]}")

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = f"Higher a year later after {up} of {n} death crosses"
SUB = "S&P 500 price change one year after each death cross since 1970, in %"
NOTE1 = ("Death cross: the 50-day average falls below the 200-day average. "
         f"Today the 50-day is still {gap:.1f}% above")
NOTE2 = f"Lower after one year: {n - up} cases, the deepest after Dec 2007 ({done['r1y'].min():.1f}%)"
SRC = (f"Source: Yahoo Finance, S&P 500 daily close (^GSPC), Jan 2, 1970 to {end:%b %-d, %Y}. "
       "Return over the next 252 trading days. Price index without dividends, before taxes and costs. "
       "History is no forecast.")


def draw(ax, fs, label_every):
    x = np.arange(len(df))
    colors = [GOLD if v > 0 else MUTED for v in df["r1y"]]
    ax.bar(x, df["r1y"], 0.7, color=colors)
    ax.axhline(0, color=STEEL, lw=1)
    ax.set_xticks(x[::label_every])
    ax.set_xticklabels([f"'{d.year % 100:02d}" for d in df["date"]][::label_every])
    ax.set_ylim(-48, 58)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%" if v else "0%")
    last = len(df) - 1
    ax.annotate(f"{df['r1y'].iloc[-1]:+.1f}%", (last, df["r1y"].iloc[-1]), xytext=(0, 6),
                textcoords="offset points", ha="center", va="bottom", color=WHITE, fontsize=fs)
    imin = int(df["r1y"].idxmin())
    ax.annotate(f"{df['r1y'].iloc[imin]:.1f}%", (imin, df["r1y"].iloc[imin]), xytext=(0, -6),
                textcoords="offset points", ha="center", va="top", color=WHITE, fontsize=fs)


if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    draw(ax, 14, 1)
    ax.tick_params(axis="x", labelsize=12)
    ax.text(0.0, 1.07, NOTE1, transform=ax.transAxes, color=WHITE, fontsize=15)
    ax.text(0.0, 1.015, NOTE2, transform=ax.transAxes, color=MUTED, fontsize=15)
    plt.subplots_adjust(left=0.08, right=0.95, top=0.70, bottom=0.11)
    name = "2026-12-15-death_cross.png"
    src_wrap = None
else:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 26)), fontsize=36, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.81, "\n".join(textwrap.wrap(SUB, 58)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.755, "\n".join(textwrap.wrap(NOTE1, 60)), fontsize=16, color=WHITE, va="top")
    fig.text(0.08, 0.695, "\n".join(textwrap.wrap(NOTE2, 60)), fontsize=16, color=MUTED, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=13, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.12, right=0.95, top=0.62, bottom=0.12)
    draw(ax, 13, 3)
    name = "2026-12-15-death_cross_4x5.png"

path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
