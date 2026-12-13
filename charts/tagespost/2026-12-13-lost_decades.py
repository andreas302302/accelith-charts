"""Tagespost 2026-12-13: lost decades vs. 20-year periods, S&P 500 real total return.

Data: Aswath Damodaran, Historical Returns on Stocks, Bonds and Bills (histretSP.xls,
updated January 2026), sheet "Returns by year", column "S&P 500 (includes dividends)"
under "Annual Real Returns" (nominal return adjusted with US CPI), mirrored in data/damodaran.
Rolling periods are calendar years; annualized = geometric (compound annual growth rate).
Output: posts/2026-12/2026-12-13-lost_decades.png
Usage: python charts/tagespost/2026-12-13-lost_decades.py [4x5]
Default 16:9 (X, Threads, Bluesky, Substack, LinkedIn); 4x5 for Instagram (..._4x5.png).
"""
import os, sys, shutil, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from accelith_style import canvas, save, label_end, GOLD, MUTED, WHITE, NAVY, STEEL, SERIF
from data import damodaran_path

raw = pd.read_excel(damodaran_path("histretSP.xls"), sheet_name="Returns by year", header=None)
hdr = raw.index[raw[0].astype(str).str.strip() == "Year"][0]
assert str(raw.iloc[hdr - 1, 20]).startswith("Annual Real Returns")
assert str(raw.iloc[hdr, 20]).startswith("Inflation Rate")
assert str(raw.iloc[hdr, 21]).startswith("S&P 500 (includes dividends)")
assert str(raw.iloc[hdr, 1]).startswith("S&P 500 (includes dividends)")
rows = raw.iloc[hdr + 1:]
rows = rows[pd.to_numeric(rows[0], errors="coerce").notna()]
yrs = rows[0].astype(int).values
real = pd.Series(rows[21].astype(float).values, index=yrs)
nom = pd.Series(rows[1].astype(float).values, index=yrs)
infl = pd.Series(rows[20].astype(float).values, index=yrs)
real, nom, infl = (s[s.index <= 2025] for s in (real, nom, infl))
assert real.index[0] == 1928 and real.index[-1] == 2025 and len(real) == 98
# consistency check: real = (1 + nominal) / (1 + inflation) - 1
assert np.allclose(real, (1 + nom) / (1 + infl) - 1, atol=1e-6)


def rolling(r, n):
    """Annualized return of every n-year calendar window, indexed by its final year."""
    return pd.Series({y + n - 1: np.prod(1 + r.loc[y:y + n - 1]) ** (1 / n) - 1
                      for y in range(r.index[0], r.index[-1] - n + 2)})


r10, r20 = rolling(real, 10), rolling(real, 20)
n10, n20 = rolling(nom, 10), rolling(nom, 20)
neg10, neg20 = r10[r10 < 0], r20[r20 < 0]
print(f"Real 10-year windows: {len(r10)}, negative: {len(neg10)} -> end years {list(neg10.index)}")
print("  values (% a year):", (neg10 * 100).round(2).to_dict())
print(f"Real 20-year windows: {len(r20)}, negative: {len(neg20)}; lowest {r20.min()*100:.2f}% a year "
      f"({r20.idxmin()-19} to {r20.idxmin()})")
print(f"Nominal 10-year windows negative: {(n10 < 0).sum()} of {len(n10)} -> {list(n10[n10 < 0].index)}")
print(f"Nominal 20-year windows negative: {(n20 < 0).sum()} of {len(n20)}")
print(f"Latest: 10y real 2016-2025 {r10.iloc[-1]*100:.2f}%, 20y real 2006-2025 {r20.iloc[-1]*100:.2f}%")

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = "Lost decades happened. Lost 20-year stretches did not."
SUB = ("S&P 500 with dividends, after inflation: annual return over every rolling "
       "10- and 20-year period, by final year")
SRC = ("Source: Aswath Damodaran, Historical Returns on Stocks, Bonds and Bills, updated Jan 2026. "
       "Calendar years 1928 to 2025, real returns (US CPI). Before taxes and costs.")
NOTE1 = f"10-year periods: negative in {len(neg10)} of {len(r10)}"
NOTE2 = (f"20-year periods: negative in {len(neg20)} of {len(r20)}, "
         f"lowest +{r20.min()*100:.1f}% a year ({r20.idxmin()-19} to {r20.idxmin()})")


def draw(ax, fs, top=20):
    ax.axhline(0, color=STEEL, lw=1.4, zorder=1)
    ax.fill_between(r10.index, r10 * 100, 0, where=r10 < 0, color=GOLD, alpha=0.35,
                    interpolate=True, lw=0, zorder=1)
    ax.plot(r10.index, r10 * 100, color=GOLD, lw=3, zorder=3)
    ax.plot(r20.index, r20 * 100, color=MUTED, lw=3, zorder=2)
    label_end(ax, r10 * 100, GOLD, f"{r10.iloc[-1]*100:.1f}%\n10 years")
    label_end(ax, r20 * 100, MUTED, f"{r20.iloc[-1]*100:.1f}%\n20 years")
    for t, dy in zip(ax.texts[-2:], (14, -14)):
        t.set_fontsize(fs)
        t.xyann = (14, dy)
    ax.set_xlim(1935, 2026)
    ax.set_ylim(-6, top)
    ax.set_xticks(range(1940, 2030, 10))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")


if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    draw(ax, 16, top=25)
    ax.set_yticks([-5, 0, 5, 10, 15, 20])
    ax.text(0.02, 0.98, NOTE1, transform=ax.transAxes, color=GOLD, fontsize=17, va="top")
    ax.text(0.02, 0.915, NOTE2, transform=ax.transAxes, color=MUTED, fontsize=17, va="top")
    name = "2026-12-13-lost_decades.png"
else:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 30)), fontsize=34, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.81, "\n".join(textwrap.wrap(SUB, 58)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.735, NOTE1, fontsize=18, color=GOLD, va="top")
    fig.text(0.08, 0.705, "\n".join(textwrap.wrap(NOTE2, 58)), fontsize=18, color=MUTED, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=14, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.35, lw=0.8)
    plt.subplots_adjust(left=0.12, right=0.80, top=0.62, bottom=0.08)
    draw(ax, 14)
    name = "2026-12-13-lost_decades_4x5.png"

path = save(fig, name)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12", name)
shutil.copy(path, dest)
print(os.path.normpath(dest))
