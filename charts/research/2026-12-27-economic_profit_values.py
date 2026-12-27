"""Research Note 2026-12-27 (Fundamental): Economic Profit Can Explain a High Market Value Without Justifying It.

Feature image for Ghost (Feature image, X card, Facebook card), 16:9.
Stacked bars: value of a hypothetical company under three paths of economic profit.
Calculated, no external data: value = capital + economic profit / (cost of capital - growth),
with cash flows at year-end and economic profit of USD 12 million in the first year.

Usage: python charts/research/2026-12-27-economic_profit_values.py [4x5]
Default 16:9 (Ghost, X, Bluesky, Substack, Threads, LinkedIn); 4x5 for Instagram.
"""
import os
import sys
import textwrap

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import matplotlib.pyplot as plt  # noqa: E402
from accelith_style import GOLD, MUTED, NAVY, SERIF, STEEL, WHITE, canvas, save  # noqa: E402

CAPITAL, ROIC, COST = 100, 0.20, 0.08
PROFIT = CAPITAL * (ROIC - COST)
GROWTH = [-0.20, 0.0, 0.04]
LABELS = ["Economic profit\ndeclines 20% a year", "Economic profit\nstays constant", "Economic profit\ngrows 4% a year"]
FUTURE = [PROFIT / (COST - g) for g in GROWTH]

TITLE = "The same economic profit can support different values"
SUB = "Value of a hypothetical company with economic profit of USD 12 million in the coming year, in USD million"
SRC = ("Source: Accelith calculation. Assumes invested capital of USD 100 million, a 20% return on capital, an 8% cost of capital, "
       "all-equity financing\nand year-end cash flows. In the growth case, added capital earns the same spread. Illustrative example.")

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"

if FOUR_FIVE:
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 28)), fontsize=36, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.80, "\n".join(textwrap.wrap(SUB, 60)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.025, "\n".join(textwrap.wrap(SRC.replace("\n", " "), 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=14, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.10, right=0.95, top=0.72, bottom=0.14)
else:
    fig, ax = canvas(TITLE, SUB, SRC)
    plt.subplots_adjust(right=0.94, bottom=0.18)

ax.set_axisbelow(True)
x = range(3)
ax.bar(x, [CAPITAL] * 3, 0.5, color=MUTED, label="Invested capital")
ax.bar(x, FUTURE, 0.5, bottom=CAPITAL, color=GOLD, label="Present value of future economic profit")
for i, f in enumerate(FUTURE):
    ax.annotate(f"{CAPITAL + f:.0f}", (i, CAPITAL + f), xytext=(0, 8), textcoords="offset points",
                ha="center", va="bottom", color=WHITE, fontsize=24)
ax.set_xticks(list(x))
ax.set_xticklabels(LABELS, fontsize=16, color=WHITE)
ax.set_xlim(-0.6, 2.6)
ax.set_ylim(0, 500)
leg = ax.legend(loc="upper left", facecolor=NAVY, edgecolor="none", framealpha=1, fontsize=16)
for txt in leg.get_texts():
    txt.set_color(WHITE)
print(save(fig, "2026-12-27-economic_profit_values" + ("_4x5" if FOUR_FIVE else "") + ".png"))
