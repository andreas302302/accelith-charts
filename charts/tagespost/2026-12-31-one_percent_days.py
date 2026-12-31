"""Marktthema 2026-12-31: how many days the S&P 500 moved 1% or more, per year.

Data: S&P 500 index (^GSPC), daily close, Yahoo Finance, mirrored in data/yahoo/spx.csv
(last observation 2026-12-30). Daily return = close / previous close - 1, price only.
A "1% day" is a trading day with an absolute return of 1% or more.
Years 1971 to 2025 are full calendar years; 2026 runs through Dec 30 (one session left).
1970 is left out because the file starts on 1970-01-02, so its first return is missing.
Output: posts/2026-12/2026-12-31-one_percent_days.png (16:9) and ..._4x5.png (Instagram)
Usage: python charts/tagespost/2026-12-31-one_percent_days.py
"""
import os, sys, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from accelith_style import SANS, SERIF
import data

close = data.yahoo("spx")["Close"]
assert str(close.index[-1].date()) == "2026-12-30"
ret = close.pct_change().dropna()
by_year = ret.groupby(ret.index.year)
days1 = by_year.apply(lambda x: int((x.abs() >= 0.01).sum()))
sessions = by_year.size()
days1 = days1.loc[1971:2026]
hist = days1.loc[1971:2025]
avg = hist.mean()
n26 = int(days1.loc[2026])

print(days1.to_string())
print(f"2026 through Dec 30: {n26} days of {sessions.loc[2026]} sessions")
print(f"Average 1971-2025: {avg:.2f} days a year (median {hist.median():.0f}), {len(hist)} years")
print(f"Full years with more 1% days than 2026: {(hist > n26).sum()} of {len(hist)}")
print("Top years:", hist.sort_values(ascending=False).head(5).to_dict())

BG = "#F6F3EC"
INK = "#1E2A35"
BAR = "#B9C2CA"
HI = "#C0502E"
AVG = "#2F6F73"
GREY = "#5D6770"

TITLE = "2026 had about as many 1% days as an average year"
SUB = ("Trading days per year on which the S&P 500 moved 1% or more, up or down, "
       "1971 to 2026")
SRC = ("Source: Yahoo Finance, S&P 500 index (^GSPC), daily closes, data through Dec 30, 2026. "
       "Price only. 2026 is through Dec 30. Calculation: Accelith.")


def draw(ax, fs):
    years = days1.index.values
    colors = [HI if y == 2026 else BAR for y in years]
    ax.bar(years, days1.values, color=colors, width=0.78, zorder=2)
    ax.axhline(avg, color=AVG, lw=2.2, ls=(0, (6, 4)), zorder=3)
    ax.text(0.015, 0.97, f"2026 (through Dec 30): {n26} days", transform=ax.transAxes,
            color=HI, fontsize=fs + 1, va="top", ha="left", family=SANS)
    ax.text(0.015, 0.905, f"Dashed line: average 1971 to 2025, {avg:.0f} days",
            transform=ax.transAxes, color=AVG, fontsize=fs + 1, va="top", ha="left",
            family=SANS)
    for y in (2008, 2002, 2022):
        ax.text(y, days1.loc[y] + 2, str(y), ha="center", va="bottom", color=GREY,
                fontsize=fs - 3, family=SANS)
    ax.set_xlim(1969.8, 2027.2)
    ax.set_ylim(0, 150)
    ax.set_yticks([0, 25, 50, 75, 100, 125, 150])
    ax.set_xticks([1971, 1980, 1990, 2000, 2010, 2020, 2026])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GREY)
    ax.tick_params(colors=GREY, labelsize=fs - 1, length=0)
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_family(SANS)
    ax.grid(axis="y", color=GREY, alpha=0.2, lw=0.8, zorder=0)
    ax.set_ylabel("Days", color=GREY, fontsize=fs - 1, family=SANS)


out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12")

# 16:9
fig, ax = plt.subplots(figsize=(16, 9), dpi=100)
fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
fig.text(0.06, 0.885, TITLE, fontsize=31, color=INK, family=SERIF)
fig.text(0.06, 0.835, SUB, fontsize=17, color=GREY, family=SANS)
fig.text(0.06, 0.03, SRC, fontsize=11.5, color=GREY, family=SANS)
plt.subplots_adjust(left=0.08, right=0.96, top=0.79, bottom=0.11)
draw(ax, 16)
p1 = os.path.normpath(os.path.join(out_dir, "2026-12-31-one_percent_days.png"))
fig.savefig(p1, facecolor=BG)
plt.close(fig)

# 4:5
fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
fig.text(0.08, 0.95, "\n".join(textwrap.wrap(TITLE, 30)), fontsize=36, color=INK,
         family=SERIF, va="top", linespacing=1.15)
fig.text(0.08, 0.80, "\n".join(textwrap.wrap(SUB, 52)), fontsize=18, color=GREY,
         family=SANS, va="top")
fig.text(0.08, 0.025, "\n".join(textwrap.wrap(SRC, 95)), fontsize=12, color=GREY, family=SANS)
plt.subplots_adjust(left=0.12, right=0.95, top=0.73, bottom=0.10)
draw(ax, 16)
p2 = os.path.normpath(os.path.join(out_dir, "2026-12-31-one_percent_days_4x5.png"))
fig.savefig(p2, facecolor=BG)
plt.close(fig)
print(p1); print(p2)
