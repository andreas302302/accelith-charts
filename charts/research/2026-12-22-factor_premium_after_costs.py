"""Research Note 2026-12-22 (Quant): Publication Shrinks a Factor Premium and Trading Costs Claim Much of the Rest.

Feature image for Ghost (Feature image, X card, Facebook card), 16:9.
Grouped bars: average monthly return of 204 long-short anomalies before and after
trading costs, in the original sample, after publication, and after publication and 2005.
Data: Chen and Velikov (2023), "Zeroing In on the Expected Returns of Anomalies",
JFQA 58 (3), Table 2, Panel B (cost-mitigated implementation).
Figures checked against the original paper before publication.

Usage: python charts/research/2026-12-22-factor_premium_after_costs.py [4x5]
Default 16:9 (Ghost, X, Bluesky, Substack, Threads, LinkedIn); 4x5 for Instagram.
"""
import os
import sys
import textwrap

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import matplotlib.pyplot as plt  # noqa: E402
from accelith_style import GOLD, MUTED, NAVY, SERIF, STEEL, WHITE, canvas, save  # noqa: E402

GROUPS = ["Original sample", "After publication", "After publication\nand after 2005"]
GROSS = [61, 16, 9]
NET = [44, 9, 4]

TITLE = "The premium shrinks, and costs take much of the rest"
SUB = "Average monthly return of 204 long-short anomalies, implemented to reduce costs, in basis points"
SRC = ("Source: Chen and Velikov (2023), Journal of Financial and Quantitative Analysis 58 (3), Table 2, Panel B. "
       "Costs are effective bid-ask spreads,\nexcluding price impact and short-sale fees. Hypothetical portfolios.")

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
    plt.subplots_adjust(bottom=0.17)

ax.set_axisbelow(True)
x = np.arange(len(GROUPS))
w = 0.34
gap = 0.01
b1 = ax.bar(x - w / 2 - gap / 2, GROSS, w, color=MUTED, label="Before trading costs")
b2 = ax.bar(x + w / 2 + gap / 2, NET, w, color=GOLD, label="After trading costs")
for bars in (b1, b2):
    for bar in bars:
        v = bar.get_height()
        ax.annotate(f"{v:.0f}", (bar.get_x() + bar.get_width() / 2, v), xytext=(0, 8),
                    textcoords="offset points", ha="center", va="bottom", color=WHITE, fontsize=20)
ax.set_xticks(x)
ax.set_xticklabels(GROUPS, fontsize=16, color=WHITE)
ax.set_xlim(-0.6, len(GROUPS) - 0.4)
ax.set_ylim(0, 70)
leg = ax.legend(loc="upper right", facecolor=NAVY, edgecolor="none", framealpha=1, fontsize=16)
for txt in leg.get_texts():
    txt.set_color(WHITE)
print(save(fig, "2026-12-22-factor_premium_after_costs" + ("_4x5" if FOUR_FIVE else "") + ".png"))
