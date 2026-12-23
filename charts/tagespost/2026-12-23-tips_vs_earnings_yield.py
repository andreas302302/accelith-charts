"""Tagespost 2026-12-23: inflation-protected 10-year Treasury yield vs S&P 500 CAPE earnings yield.

Data:
- 10-year TIPS real yield (Federal Reserve H.15, mirrored as data/fred/DFII10.csv), daily,
  averaged per calendar month (December 2026: month to date, Dec 1 to the last observation).
- S&P 500 CAPE earnings yield = 100 / CAPE (Robert Shiller, data/shiller/data.csv, column PE10),
  monthly. CAPE uses ten years of inflation-adjusted earnings, so both lines are yields above inflation.
Period: January 2003 (first month of the H.15 TIPS series) to December 2026.
Output: posts/2026-12/2026-12-23-tips_vs_earnings_yield.png
Usage: python charts/tagespost/2026-12-23-tips_vs_earnings_yield.py [4x5]
Default 16:9 (X, Threads, Bluesky, Substack, LinkedIn); 4x5 for Instagram (..._4x5.png).
"""
import os, sys, shutil, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from accelith_style import canvas, save, GOLD, MUTED, WHITE, NAVY, STEEL, SERIF
from data import fred, shiller

tips_d = fred("DFII10")
tips = tips_d.resample("MS").mean()
sh = shiller()
ey = (100 / sh["PE10"]).dropna()
ey.index = ey.index.to_period("M").to_timestamp()
df = pd.concat([ey.rename("ey"), tips.rename("tips")], axis=1).dropna()
df = df.loc["2003-01-01":]
df["gap"] = df["ey"] - df["tips"]
first, last = df.index[0], df.index[-1]
assert first == pd.Timestamp("2003-01-01"), first
neg = df[df["gap"] < 0]
first_neg = neg.index[0]
pos_before = df.loc[:first_neg - pd.Timedelta(days=1), "gap"]

print(f"Period {first:%Y-%m} to {last:%Y-%m}, {len(df)} months; TIPS daily last obs {tips_d.index[-1]:%Y-%m-%d} = {tips_d.iloc[-1]:.2f}")
print(f"Dec 2026 TIPS monthly mean (month to date): {df['tips'].iloc[-1]:.4f}  from {tips_d['2026-12'].count()} daily values")
print(f"Dec 2026 CAPE {sh['PE10'].dropna().iloc[-1]:.2f} -> earnings yield {df['ey'].iloc[-1]:.4f}")
print(f"First month with TIPS above CAPE earnings yield: {first_neg:%Y-%m}")
print(f"All {len(pos_before)} months before that had earnings yield above TIPS: {(pos_before > 0).all()}, min gap {pos_before.min():.3f} in {pos_before.idxmin():%Y-%m}")
print("Months with TIPS above:", [f"{d:%Y-%m}" for d in neg.index])
print(df.tail(6).round(3))

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = "Inflation-protected bonds now yield more than stocks earn"
SUB = "Yields above inflation, monthly, Jan 2003 to Dec 2026, in %"
SRC = (f"Sources: Federal Reserve H.15 (10-year TIPS yield, monthly average of daily values, Dec 2026 through "
       f"{tips_d.index[-1]:%b %-d}); Robert Shiller (S&P 500 CAPE, Dec 2026). Earnings yield = 1 / CAPE.")
NOTE = f"Until {first_neg:%B %Y}, stocks earned more in every month since 2003"
L_EY = f"{df['ey'].iloc[-1]:.1f}%\nS&P 500 earnings\nyield (CAPE)"
L_TI = f"{df['tips'].iloc[-1]:.2f}%\n10-year inflation-\nprotected Treasury"


def draw(ax, fs):
    ax.plot(df.index, df["tips"], color=MUTED, lw=2.5)
    ax.plot(df.index, df["ey"], color=GOLD, lw=3)
    ax.axhline(0, color=STEEL, lw=1)
    ax.set_xlim(first, last)
    ax.set_ylim(-2, 8)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.xaxis.set_major_locator(mdates.YearLocator(5, month=1, day=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    for key, color, label, dy in (("ey", GOLD, L_EY, -34), ("tips", MUTED, L_TI, 34)):
        s = df[key]
        ax.scatter([s.index[-1]], [s.iloc[-1]], color=color, s=60, zorder=3)
        ax.annotate(label, (s.index[-1], s.iloc[-1]), xytext=(14, dy), textcoords="offset points",
                    va="center", color=color, fontsize=fs, annotation_clip=False)


if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    plt.subplots_adjust(left=0.08, right=0.82, top=0.76, bottom=0.11)
    draw(ax, 15)
    ax.text(0.02, 0.04, NOTE, transform=ax.transAxes, color=WHITE, fontsize=16, va="bottom")
    name = "2026-12-23-tips_vs_earnings_yield.png"
else:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 30)), fontsize=34, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.775, "\n".join(textwrap.wrap(SUB, 64)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.745, "\n".join(textwrap.wrap(NOTE, 52)), fontsize=17, color=WHITE, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=14, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.11, right=0.70, top=0.66, bottom=0.08)
    draw(ax, 14)
    name = "2026-12-23-tips_vs_earnings_yield_4x5.png"

path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
