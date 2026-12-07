"""Research post 2026-12-14 (Quant): Defensive Assets Are a Bet on the Next Shock.

Bar chart: in every calendar year with a negative S&P 500 total return since 1928,
the return of the S&P 500 and of 10-year US Treasuries side by side.
Data: Damodaran, histretSP.xls, sheet "Returns by year" (nominal, before taxes and costs).

Usage: python charts/research/2026-12-14-bonds_in_stock_down_years.py [4x5]
Default 16:9 (X, Bluesky, Substack, Threads); 4x5 for Instagram (horizontal bars).
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import matplotlib.pyplot as plt  # noqa: E402
from accelith_style import GOLD, MUTED, NAVY, SANS, SERIF, STEEL, WHITE, canvas, save  # noqa: E402
from data import damodaran_path  # noqa: E402

raw = pd.read_excel(damodaran_path("histretSP.xls"), "Returns by year", header=None)
t = raw.iloc[20:, [0, 1, 4]]
t.columns = ["year", "stocks", "bonds"]
t = t[pd.to_numeric(t["year"], errors="coerce").between(1900, 2100)].astype(float)
t["year"] = t["year"].astype(int)
first, last = t["year"].min(), t["year"].max()
down = t[t["stocks"] < 0].reset_index(drop=True)
both = down[down["bonds"] < 0]

print(f"Data {first} to {last}: {len(down)} years with negative stock returns")
print(f"Bonds also negative in {len(both)} of them: {list(both['year'])}")
print(down.assign(stocks=lambda d: (d.stocks * 100).round(1),
                  bonds=lambda d: (d.bonds * 100).round(1)).to_string(index=False))

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"
TITLE = "When stocks fell, Treasuries usually held up. Not in 2022."
SUB = f"Annual return in every year the S&P 500 lost money, {first} to {last}, in %"
SRC = (f"Source: Damodaran Online, Historical Returns on Stocks, Bonds and Bills (data through {last}). "
       "S&P 500 with dividends, 10-year US Treasury total return, nominal. Before taxes and costs.")
r22 = down[down["year"] == 2022].iloc[0]
note22 = f"2022\nStocks {r22.stocks * 100:.1f}%\nTreasuries {r22.bonds * 100:.1f}%"

if not FOUR_FIVE:
    fig, ax = canvas(TITLE, SUB, SRC)
    x = np.arange(len(down))
    w = 0.4
    ax.bar(x - w / 2, down["stocks"] * 100, w, color=MUTED, label="S&P 500")
    ax.bar(x + w / 2, down["bonds"] * 100, w, color=GOLD, label="10-year Treasuries")
    ax.axhline(0, color=STEEL, lw=1)
    ax.set_xticks(x)
    ax.set_xticklabels([str(y) for y in down["year"]], rotation=90, fontsize=12)
    ax.set_xlim(-0.8, len(down) - 0.2)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f}" if v else "0")
    i = int(down.index[down["year"] == 2022][0])
    ax.annotate(note22, (i, r22.bonds * 100), xytext=(30, -10), textcoords="offset points",
                color=WHITE, fontsize=15, va="top", annotation_clip=False)
    leg = ax.legend(loc="upper left", frameon=False, fontsize=15, ncol=2)
    name = "2026-12-14-bonds_in_stock_down_years.png"
else:
    import textwrap
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 30)), fontsize=34, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.80, "\n".join(textwrap.wrap(SUB.replace(", in %", ","), 70) + ["in %"]), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.022, "\n".join(textwrap.wrap(SRC, 105)), fontsize=11, color=STEEL)
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=13, length=0)
    ax.grid(axis="x", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.13, right=0.94, top=0.72, bottom=0.08)
    y = np.arange(len(down))[::-1]
    h = 0.4
    ax.barh(y + h / 2, down["stocks"] * 100, h, color=MUTED, label="S&P 500")
    ax.barh(y - h / 2, down["bonds"] * 100, h, color=GOLD, label="10-year Treasuries")
    ax.axvline(0, color=STEEL, lw=1)
    ax.set_yticks(y)
    ax.set_yticklabels([str(v) for v in down["year"]])
    ax.set_ylim(-0.8, len(down) - 0.2)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:+.0f}" if v else "0")
    ax.set_xlim(-48, 24)
    yi = y[int(down.index[down["year"] == 2022][0])]
    ax.text(-47, yi + 1.0, note22, color=WHITE, fontsize=14, va="center", ha="left")
    leg = ax.legend(loc="upper left", bbox_to_anchor=(0, 1.06), frameon=False, fontsize=15, ncol=2)
    name = "2026-12-14-bonds_in_stock_down_years_4x5.png"

for txt in leg.get_texts():
    txt.set_color(WHITE)
save(fig, name)
