"""Research Note 2026-12-11 (Fundamental): High Profitability Is Not Evidence of Earnings Quality.

Feature image for Ghost (Feature image, X card, Facebook card), 16:9.
Grouped bars: active return per year of the return-on-assets signal and the accrual
signal, in a standard quality approach and after neutralizing sector, country and style.
Data: FTSE Russell, "Quality still works: Its character has changed" (November 2026),
Tables 2 and 3. FTSE Developed, simulated, December 2005 to December 2025.
Figures checked against the original paper before publication.

Usage: python charts/research/2026-12-11-roa_vs_accruals.py [4x5]
Default 16:9 (Ghost, X, Bluesky, Substack, Threads, LinkedIn); 4x5 for Instagram.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from accelith_style import GOLD, MUTED, STEEL, WHITE, canvas, save  # noqa: E402

GROUPS = ["Standard quality approach", "Sector, country and style neutralized"]
ROA = [1.10, 0.07]
ACCRUALS = [0.21, 0.35]

TITLE = "Within comparable groups, the accrual signal leads"
SUB = "Active return per year of two quality signals, FTSE Developed, simulated, Dec 2005 to Dec 2025, in %"
SRC = ("Source: FTSE Russell, Quality still works: Its character has changed (November 2026), Tables 2 and 3. "
       "Simulated, back-tested results. Accrual signal favors low accruals.")

FOUR_FIVE = len(sys.argv) > 1 and sys.argv[1] == "4x5"

if FOUR_FIVE:
    import textwrap
    import matplotlib.pyplot as plt
    from accelith_style import NAVY, SERIF
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 28)), fontsize=36, color=WHITE,
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.80, "\n".join(textwrap.wrap(SUB, 60)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.025, "\n".join(textwrap.wrap(SRC, 100)), fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=14, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.10, right=0.95, top=0.68, bottom=0.12)
    GROUPS = ["Standard quality\napproach", "Sector, country and\nstyle neutralized"]
else:
    fig, ax = canvas(TITLE, SUB, SRC)
x = np.arange(len(GROUPS))
w = 0.32
b1 = ax.bar(x - w / 2, ROA, w, color=MUTED, label="Return on assets")
b2 = ax.bar(x + w / 2, ACCRUALS, w, color=GOLD, label="Accrual signal")
for bars in (b1, b2):
    for bar in bars:
        v = bar.get_height()
        ax.annotate(f"{v:.2f}%", (bar.get_x() + bar.get_width() / 2, v), xytext=(0, 8),
                    textcoords="offset points", ha="center", va="bottom", color=WHITE, fontsize=18)
ax.axhline(0, color=STEEL, lw=1)
ax.set_xticks(x)
ax.set_xticklabels(GROUPS, fontsize=16, color=WHITE)
ax.set_xlim(-0.6, len(GROUPS) - 0.4)
ax.set_ylim(0, 1.3)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}")
leg = ax.legend(loc="upper right", frameon=False, fontsize=16)
for txt in leg.get_texts():
    txt.set_color(WHITE)
print(save(fig, "2026-12-11-roa_vs_accruals_4x5.png" if FOUR_FIVE else "2026-12-11-roa_vs_accruals.png"))
