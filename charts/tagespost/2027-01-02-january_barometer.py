"""Marktthema 2027-01-02: How often the "January barometer" called the S&P 500's year, 1971 to 2026.

Data: Yahoo Finance, S&P 500 index (^GSPC) daily closes, price only (data/yahoo/spx.csv).
January return = last close of January / last close of previous December - 1.
Full-year return = last close of December / last close of previous December - 1.
Barometer "right" when January and the full year have the same sign.
Comparison: assuming every year ends higher.
Output: posts/2027-01/2027-01-02-january_barometer.png (16:9) and ..._4x5.png (Instagram)
Usage: python charts/tagespost/2027-01-02-january_barometer.py [4x5]
"""
import os, sys, shutil, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
from accelith_style import SERIF, SANS
from data import yahoo

s = yahoo("spx")["Close"]
m = s.resample("ME").last()
rows = []
for y in range(1971, 2027):
    dp = m[f"{y-1}-12"].iloc[0]
    jan = m[f"{y}-01"].iloc[0]
    dec = m[f"{y}-12"].iloc[0]
    rows.append((y, jan / dp - 1, dec / dp - 1))
df = pd.DataFrame(rows, columns=["year", "jan", "full"]).set_index("year")
assert s.index[-1] == pd.Timestamp("2026-12-31")
assert len(df) == 56

df["hit"] = (df.jan > 0) == (df.full > 0)
hits = int(df.hit.sum())
up_years = int((df.full > 0).sum())
n = len(df)
uu = int(((df.jan > 0) & (df.full > 0)).sum())
ud = int(((df.jan > 0) & (df.full <= 0)).sum())
du = int(((df.jan <= 0) & (df.full > 0)).sum())
dd = int(((df.jan <= 0) & (df.full <= 0)).sum())
print(f"Years {n}: barometer right {hits} ({hits/n*100:.1f}%), up years {up_years} ({up_years/n*100:.1f}%)")
print(f"Jan up & year up {uu}, Jan up & year down {ud}, Jan down & year up {du}, Jan down & year down {dd}")
print("Misses:", list(df.index[~df.hit]))
print((df[["jan", "full"]] * 100).round(2).to_string())

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
BG = "#F6F4EF"
INK = "#0D1F3C"
GREY = "#6B7280"
HIT = "#2F5D50"
MISS = "#C0533A"

TITLE = f"The January barometer called {hits} of {n} years"
SUB = ("S&P 500: January and the full calendar year moved in the same direction, 1971 to 2026, "
       "price only")
NOTE = f"Assuming every year ends higher: right in {up_years} of {n}"
SRC = ("Source: Yahoo Finance, S&P 500 index (^GSPC) daily closes, data through Dec 31, 2026. "
       "Returns from the last close of the prior December, without dividends.")

if FOUR_FIVE:
    fig = plt.figure(figsize=(10.8, 13.5), dpi=100)
    cols = 7
    grid = [0.08, 0.12, 0.84, 0.56]
    fs_t, fs_s, fs_y = 36, 17, 17
else:
    fig = plt.figure(figsize=(16, 9), dpi=100)
    cols = 14
    grid = [0.06, 0.12, 0.88, 0.56]
    fs_t, fs_s, fs_y = 36, 17, 17
fig.patch.set_facecolor(BG)

if FOUR_FIVE:
    fig.text(0.08, 0.955, "\n".join(textwrap.wrap(TITLE, 26)), fontsize=fs_t, color=INK,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.835, "\n".join(textwrap.wrap(SUB, 58)), fontsize=fs_s, color=GREY, va="top")
    fig.text(0.08, 0.755, NOTE, fontsize=19, color=INK, va="top", weight="bold")
    fig.text(0.08, 0.025, "\n".join(textwrap.wrap(SRC, 98)), fontsize=11.5, color=GREY)
else:
    fig.text(0.06, 0.90, TITLE, fontsize=fs_t, color=INK, family=SERIF, va="top")
    fig.text(0.06, 0.805, SUB, fontsize=fs_s, color=GREY, va="top")
    fig.text(0.06, 0.755, NOTE, fontsize=19, color=INK, va="top", weight="bold")
    fig.text(0.06, 0.035, SRC, fontsize=11.5, color=GREY)

ax = fig.add_axes(grid)
ax.set_facecolor(BG)
nrows = -(-n // cols)
ax.set_xlim(0, cols)
ax.set_ylim(nrows, 0)
ax.axis("off")
for i, (yr, r) in enumerate(df.iterrows()):
    c, rr = i % cols, i // cols
    color = HIT if r.hit else MISS
    ax.add_patch(FancyBboxPatch((c + 0.06, rr + 0.08), 0.88, 0.84,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                facecolor=color, edgecolor="none"))
    ax.text(c + 0.5, rr + 0.5, str(yr), ha="center", va="center", color="white",
            fontsize=fs_y, family=SANS)

leg = [Patch(facecolor=HIT, label=f"Same direction ({hits})"),
       Patch(facecolor=MISS, label=f"Opposite direction ({n - hits})")]
fig.legend(handles=leg, loc="lower left",
           bbox_to_anchor=(0.075, 0.065) if FOUR_FIVE else (0.055, 0.065),
           ncol=2, frameon=False, fontsize=16, labelcolor=INK, handlelength=1.2)

name = "2027-01-02-january_barometer" + ("_4x5" if FOUR_FIVE else "") + ".png"
dest_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2027-01")
os.makedirs(dest_dir, exist_ok=True)
dest = os.path.normpath(os.path.join(dest_dir, name))
fig.savefig(dest, facecolor=BG)
print(dest)
