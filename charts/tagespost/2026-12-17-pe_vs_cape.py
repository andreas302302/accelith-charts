"""Tagespost 2026-12-17: the one-year P/E exploded in 2009 when earnings collapsed; the Shiller CAPE stayed moderate.

Data: Robert Shiller, Online Data (GitHub mirror in data/shiller/data.csv), monthly.
Trailing P/E = monthly average price / trailing 12-month reported earnings (column Earnings).
CAPE = column PE10 (price / 10-year average of inflation-adjusted earnings).
Output: posts/2026-12/2026-12-17-pe_vs_cape.png (16:9) or ..._4x5.png
Usage: python charts/tagespost/2026-12-17-pe_vs_cape.py [4x5]
"""
import os, sys, shutil, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from accelith_style import canvas, save, GOLD, MUTED, WHITE, NAVY, STEEL, SERIF
from data import shiller

d = shiller()
pe = (d["SP500"] / d["Earnings"]).dropna().loc["1990-01":]
cape = d["PE10"].dropna().loc["1990-01":]
pk = pe.loc["2008":"2010"].idxmax()
mean_cape = d["PE10"].dropna().mean()
print(f"Trailing P/E peak: {pk:%b %Y} = {pe.loc[pk]:.1f} (price {d.loc[pk,'SP500']:.2f}, earnings {d.loc[pk,'Earnings']:.2f})")
print(f"CAPE same month: {cape.loc[pk]:.2f}")
print(f"CAPE long-run mean {d['PE10'].dropna().index[0]:%b %Y} to {d['PE10'].dropna().index[-1]:%b %Y}: {mean_cape:.2f}")
print(f"Earnings Sep 2007 vs {pk:%b %Y}: {d.loc['2007-09-01','Earnings']:.2f} -> {d.loc[pk,'Earnings']:.2f} ({(d.loc[pk,'Earnings']/d.loc['2007-09-01','Earnings']-1)*100:.1f}%)")
print(f"Price Sep 2007 vs {pk:%b %Y}: {d.loc['2007-09-01','SP500']:.2f} -> {d.loc[pk,'SP500']:.2f}")
print(f"Last P/E {pe.index[-1]:%b %Y}: {pe.iloc[-1]:.1f}; last CAPE {cape.index[-1]:%b %Y}: {cape.iloc[-1]:.1f}")

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = "When profits collapse, the P/E explodes"
SUB = f"S&P 500, monthly, Jan 1990 to {cape.index[-1]:%b %Y}: price to last 12 months' earnings vs. Shiller CAPE (10-year average real earnings)"
SRC = (f"Source: Robert Shiller, Online Data. Reported earnings available through {pe.index[-1]:%b %Y}, "
       f"CAPE through {cape.index[-1]:%b %Y}. Data as of Dec 2026.")
PEAK = f"{pk:%B %Y}: P/E {pe.loc[pk]:.0f}, CAPE {cape.loc[pk]:.0f}"

def draw(ax, dy):
    ax.plot(cape.index, cape, color=MUTED, lw=2.5)
    ax.plot(pe.index, pe, color=GOLD, lw=3)
    ax.set_xlim(pe.index[0], cape.index[-1])
    ax.set_ylim(0, 135)
    ax.set_yticks([20, 40, 60, 80, 100, 120])
    ax.scatter([pk], [pe.loc[pk]], color=GOLD, s=60, zorder=3)
    ax.annotate(PEAK, (pk, pe.loc[pk]), xytext=(-16, -4), textcoords="offset points",
                ha="right", va="center", color=WHITE, fontsize=16)
    for s, color, label, off in ((pe, GOLD, "P/E", -dy), (cape, MUTED, "CAPE", dy)):
        ax.scatter([s.index[-1]], [s.iloc[-1]], color=color, s=60, zorder=3)
        ax.annotate(f"{s.iloc[-1]:.1f}\n{label}\n{s.index[-1]:%b %Y}", (s.index[-1], s.iloc[-1]),
                    xytext=(14, off), textcoords="offset points", va="center", color=color,
                    fontsize=16, annotation_clip=False)

if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    draw(ax, 30)
    name = "2026-12-17-pe_vs_cape.png"
else:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 26)), fontsize=36, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.81, "\n".join(textwrap.wrap(SUB, 58)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=14, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.10, right=0.78, top=0.70, bottom=0.08)
    ax.xaxis.set_major_locator(mdates.YearLocator(10, month=1, day=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    draw(ax, 34)
    name = "2026-12-17-pe_vs_cape_4x5.png"

path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
