"""Tagespost 2026-12-27: SPY price change overnight (close to next open) vs. during trading hours (open to close), by calendar year.

Data: Yahoo Finance daily Open and Close of SPY (unadjusted, price only), mirrored in data/yahoo.
Overnight return of a day = Open(t) / Close(t-1) - 1, trading-hours return = Close(t) / Open(t) - 1,
compounded over all trading days of a year. Both together equal the year's price change from close to close.
Output: posts/2026-12/2026-12-27-overnight_vs_trading_hours.png
Usage: python charts/tagespost/2026-12-27-overnight_vs_trading_hours.py [4x5]
Default 16:9 (X, Threads, Bluesky, Substack, LinkedIn); 4x5 for Instagram (..._4x5.png).
"""
import os, sys, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np
import textwrap
import matplotlib.pyplot as plt
from accelith_style import canvas, save, GOLD, MUTED, WHITE, NAVY, STEEL, SERIF
from data import yahoo

d = yahoo("spy")[["Open", "Close"]].copy()
d["on"] = d["Open"] / d["Close"].shift(1)
d["tr"] = d["Close"] / d["Open"]
d = d.loc["2015-12-31":]
end = d.index[-1]
rows = []
for y in range(2016, end.year + 1):
    s = d[d.index.year == y]
    on, tr = s["on"].prod() - 1, s["tr"].prod() - 1
    prev_close = d.loc[:f"{y-1}-12-31", "Close"].iloc[-1]
    cc = s["Close"].iloc[-1] / prev_close - 1
    assert abs((1 + on) * (1 + tr) - 1 - cc) < 1e-9
    rows.append((y, on * 100, tr * 100, cc * 100, len(s)))
    print(f"{y}: overnight {on*100:+.2f}%  trading hours {tr*100:+.2f}%  close-to-close {cc*100:+.2f}%  days {len(s)}")
years = [r[0] for r in rows]
on = np.array([r[1] for r in rows])
tr = np.array([r[2] for r in rows])
print("Years with trading hours ahead:", [y for y, a, b, *_ in rows if b > a])
print(f"Last observation: {end:%Y-%m-%d}")

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = "Overnight or trading hours: the better half keeps changing"
SUB = f"Price change of SPY, the oldest S&P 500 ETF, by calendar year, 2016 to {end:%b %-d, %Y} (%)"
SRC = (f"Source: Yahoo Finance, SPY daily open and close, Dec 31, 2015 to {end:%b %-d, %Y}. Overnight: close to next open; "
       "trading hours: open to close. Price only, before taxes and costs.")
LEG_ON, LEG_TR = "overnight (close to next open)", "trading hours (open to close)"


def draw(ax, fs):
    x = np.arange(len(years))
    w = 0.38
    ax.bar(x - w / 2, on, w, color=GOLD, label=LEG_ON)
    ax.bar(x + w / 2, tr, w, color=MUTED, label=LEG_TR)
    ax.axhline(0, color=STEEL, lw=1)
    ax.set_xticks(x)
    ax.set_xticklabels([str(y) for y in years])
    ax.set_ylim(-22, 28)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%" if v else "0%")
    i = len(years) - 1
    ax.annotate(f"{on[i]:+.1f}%", (x[i] - w / 2, on[i]), xytext=(0, 6), textcoords="offset points",
                ha="center", va="bottom", color=GOLD, fontsize=fs)
    ax.annotate(f"{tr[i]:+.1f}%", (x[i] + w / 2, tr[i]), xytext=(0, -6), textcoords="offset points",
                ha="center", va="top", color=MUTED, fontsize=fs)
    leg = ax.legend(loc="upper left", frameon=False, fontsize=fs - 1)
    for t in leg.get_texts():
        t.set_color(WHITE)


if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    draw(ax, 15)
    name = "2026-12-27-overnight_vs_trading_hours.png"
else:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 26)), fontsize=36, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.715, "\n".join(textwrap.wrap(SUB, 58)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=13, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.13, right=0.95, top=0.62, bottom=0.08)
    draw(ax, 15)
    name = "2026-12-27-overnight_vs_trading_hours_4x5.png"

path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
