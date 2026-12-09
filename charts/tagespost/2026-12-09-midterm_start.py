"""Tagespost 2026-12-09: S&P 500 after US midterm elections since 1970.

Blue bars: lowest close within the first 20 trading days after election day vs. the election-day close.
Gold bars: price change one year after election day (first trading day on or after the anniversary).
Data: Yahoo Finance ^GSPC daily close (price index, dividends excluded), mirrored in data/yahoo/spx.csv.
Output: posts/2026-12/2026-12-09-midterm_start.png
Usage: python charts/tagespost/2026-12-09-midterm_start.py [4x5]
Default 16:9 (X, Threads, Bluesky, Substack); 4x5 for Instagram (..._4x5.png).
"""
import os, sys, shutil, textwrap, datetime as dt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from accelith_style import canvas, save, GOLD, MUTED, WHITE, NAVY, STEEL, SERIF
from data import yahoo

s = yahoo("spx")["Close"].loc[:"2026-12-07"]  # last close cross-checked on FRED SP500
end = s.index[-1]


def election_day(y):
    d = dt.date(y, 11, 2)  # first Tuesday after the first Monday in November
    while d.weekday() != 1:
        d += dt.timedelta(1)
    return pd.Timestamp(d)


rows = []
for y in range(1970, 2027, 4):
    e = election_day(y)
    i = s.index.searchsorted(e)
    assert s.index[i] == e, f"no close on election day {e.date()}"
    p0 = s.iloc[i]
    win = s.iloc[i + 1:i + 21]
    r13 = win.min() / p0 - 1
    dlow = win.idxmin().date()
    t = e + pd.DateOffset(years=1)
    r1y = s.iloc[s.index.searchsorted(t)] / p0 - 1 if t <= end else np.nan
    rows.append(dict(year=y, eday=e.date(), d13=dlow, n=len(win),
                     p0=p0, r13=r13 * 100, r1y=r1y * 100))
df = pd.DataFrame(rows).set_index("year")
print(df.round(2).to_string())
past = df.loc[:2022]
print(f"Data end {end:%Y-%m-%d}")
print(f"2026 low within first 20 trading days: {df.loc[2026, 'r13']:.2f}% (on {df.loc[2026, 'd13']}, window {df.loc[2026, 'n']} days)")
print(f"Weaker earlier lows: {past[past['r13'] < df.loc[2026, 'r13']]['r13'].round(2).to_dict()}")
print(f"Second weakest earlier low: {past['r13'].nsmallest(2).round(2).to_dict()}")
print(f"Earlier midterm years higher after one year: {(past['r1y'] > 0).sum()} of {len(past)}, "
      f"range {past['r1y'].min():.1f}% to {past['r1y'].max():.1f}%")
print(f"2026 since election day to {end:%Y-%m-%d}: {(s.iloc[-1] / df.loc[2026, 'p0'] - 1) * 100:.2f}%")

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = "Sharpest post-midterm drop since 1974"
SUB = "S&P 500 price change after US midterm election day, in %"
NOW = (s.iloc[-1] / df.loc[2026, "p0"] - 1) * 100
NOTE1 = (f"2026: low of {df.loc[2026, 'r13']:.1f}% on Nov 20, {NOW:.1f}% on {end:%b %-d}. "
         f"Only 1974 fell further ({df.loc[1974, 'r13']:.1f}%)")
NOTE2 = (f"All {len(past)} earlier cases higher one year after election day "
         f"({past['r1y'].min():+.1f}% to {past['r1y'].max():+.1f}%)")
SRC = (f"Source: Yahoo Finance, S&P 500 daily close (^GSPC), Nov 3, 1970 to {end:%b %-d, %Y}. "
       "Price index without dividends, before taxes and costs. 14 earlier cases; history is no forecast.")


def draw(ax, fs):
    x = np.arange(len(df))
    w = 0.38
    ax.bar(x - w / 2, df["r13"], w, color=MUTED, label="low within first 20 trading days")
    ax.bar(x + w / 2, df["r1y"].fillna(0), w, color=GOLD, label="one year later")
    ax.axhline(0, color=STEEL, lw=1)
    ax.set_xticks(x)
    ax.set_xticklabels([f"'{y % 100:02d}" for y in df.index])
    ax.set_ylim(-13, 32)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%" if v else "0%")
    i26 = len(df) - 1
    ax.annotate(f"{df.loc[2026, 'r13']:.1f}%", (i26 - w / 2, df.loc[2026, "r13"]), xytext=(-14, 0),
                textcoords="offset points", ha="right", va="center", color=WHITE, fontsize=fs)
    ax.text(i26 + w / 2, 1.0, "open", ha="center", va="bottom", color=MUTED, fontsize=fs - 1, rotation=90)
    leg = ax.legend(loc="upper left", frameon=False, fontsize=fs - 1, labelcolor=MUTED, ncol=2)


if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    draw(ax, 15)
    ax.text(0.0, 1.07, NOTE1, transform=ax.transAxes, color=WHITE, fontsize=15)
    ax.text(0.0, 1.015, NOTE2, transform=ax.transAxes, color=GOLD, fontsize=15)
    plt.subplots_adjust(left=0.08, right=0.95, top=0.70, bottom=0.11)
    ax.set_ylim(-13, 36)
    name = "2026-12-09-midterm_start.png"
else:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 22)), fontsize=36, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.81, "\n".join(textwrap.wrap(SUB, 58)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.765, "\n".join(textwrap.wrap(NOTE1, 60)), fontsize=16, color=WHITE, va="top")
    fig.text(0.08, 0.705, "\n".join(textwrap.wrap(NOTE2, 60)), fontsize=16, color=GOLD, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=13, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.12, right=0.95, top=0.63, bottom=0.08)
    draw(ax, 14)
    ax.set_ylim(-13, 36)
    name = "2026-12-09-midterm_start_4x5.png"

path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
