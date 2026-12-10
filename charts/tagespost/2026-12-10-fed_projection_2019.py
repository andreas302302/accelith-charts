"""Tagespost 2026-12-10: Fed rate projection of December 2018 vs. what happened in 2019.

Line: effective federal funds rate, monthly average (FRED FEDFUNDS, mirrored in data/fred).
Projection values are quoted from the Federal Reserve's Summary of Economic Projections
(Dec 19, 2018: median 2.4% for end-2018, 2.9% for end-2019) and are shown as text only.
Output: posts/2026-12/2026-12-10-fed_projection_2019.png
Usage: python charts/tagespost/2026-12-10-fed_projection_2019.py [4x5]
Default 16:9 (X, Threads, Bluesky, Substack); 4x5 for Instagram (..._4x5.png).
"""
import os, sys, shutil, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from accelith_style import canvas, save, GOLD, MUTED, WHITE, NAVY, STEEL, SERIF
from data import fred

ff = fred("FEDFUNDS").loc["2017-01-01":"2020-02-01"]
dec18, dec19 = ff.loc["2018-12-01"], ff.loc["2019-12-01"]
peak = ff.loc["2019-01-01":"2019-07-01"].max()
print(ff.loc["2018-10-01":"2020-02-01"].to_string())
print(f"Dec 2018 {dec18:.2f}%, peak Jan-Jul 2019 {peak:.2f}%, Dec 2019 {dec19:.2f}%")

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = "The Fed projected higher rates for 2019, then cut"
SUB = "Effective federal funds rate, monthly average, in %, Jan 2017 to Feb 2020"
SRC = ("Source: Federal Reserve Bank of St. Louis (FRED, series FEDFUNDS, retrieved Dec 10, 2026); "
       "Federal Reserve, Summary of Economic Projections, Dec 19, 2018.")
NOTE1 = "Dec 2018: Fed median projection for end of 2019 at 2.9%, up from 2.4% for end of 2018"
NOTE2 = "2019: three rate cuts instead, in July, September and October"


def draw(ax, fs):
    ax.axvspan(pd.Timestamp("2019-01-01"), pd.Timestamp("2019-12-31"), color=STEEL, alpha=0.18, lw=0)
    ax.plot(ff.index, ff.values, color=GOLD, lw=3)
    for d, v, txt, dy, dx in ((pd.Timestamp("2018-12-01"), dec18, f"Dec 2018\n{dec18:.2f}%", 34, -34),
                          (pd.Timestamp("2019-12-01"), dec19, f"Dec 2019\n{dec19:.2f}%", -40, 0)):
        ax.scatter([d], [v], color=GOLD, s=60, zorder=3)
        ax.annotate(txt, (d, v), xytext=(dx, dy), textcoords="offset points", ha="center",
                    va="center", color=WHITE, fontsize=fs)
    ax.set_xlim(ff.index[0], ff.index[-1])
    ax.set_ylim(0, 3.2)
    ax.set_yticks([0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    ax.xaxis.set_major_locator(mdates.YearLocator(1, month=1, day=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}%")


if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    draw(ax, 15)
    ax.text(0.02, 0.97, NOTE1, transform=ax.transAxes, color=WHITE, fontsize=16, va="top")
    ax.text(0.02, 0.90, NOTE2, transform=ax.transAxes, color=MUTED, fontsize=16, va="top")
    name = "2026-12-10-fed_projection_2019.png"
else:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 26)), fontsize=36, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.81, "\n".join(textwrap.wrap(SUB, 58)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.745, "\n".join(textwrap.wrap(NOTE1, 56)), fontsize=17, color=WHITE, va="top")
    fig.text(0.08, 0.685, "\n".join(textwrap.wrap(NOTE2, 56)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=14, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.13, right=0.92, top=0.60, bottom=0.08)
    draw(ax, 15)
    name = "2026-12-10-fed_projection_2019_4x5.png"

path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
