"""Shared layout for research posts that compare two values (16:9 and 4:5)."""
import os
import sys
import textwrap

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import matplotlib.pyplot as plt  # noqa: E402
from accelith_style import GOLD, MUTED, NAVY, SERIF, STEEL, WHITE, canvas, save  # noqa: E402


def two_bars(title, sub, src, labels, values, fmt, ylim, name, four_five=False):
    if four_five:
        fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
        fig.patch.set_facecolor(NAVY)
        ax.set_facecolor(NAVY)
        fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
        fig.text(0.08, 0.925, "\n".join(textwrap.wrap(title, 26)), fontsize=36, color=WHITE,
                 family=SERIF, va="top", linespacing=1.15)
        fig.text(0.08, 0.80, "\n".join(textwrap.wrap(sub, 60)), fontsize=17, color=MUTED, va="top")
        fig.text(0.08, 0.025, "\n".join(textwrap.wrap(src, 100)), fontsize=11.5, color=STEEL)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(STEEL)
        ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
        plt.subplots_adjust(left=0.10, right=0.95, top=0.72, bottom=0.14)
    else:
        fig, ax = canvas(title, sub, src)
        plt.subplots_adjust(bottom=0.17)
    ax.tick_params(colors=MUTED, labelsize=14, length=0)
    ax.set_axisbelow(True)
    bars = ax.bar(range(2), values, 0.5, color=[GOLD, MUTED])
    for bar, v in zip(bars, values):
        ax.annotate(fmt.format(v), (bar.get_x() + bar.get_width() / 2, v), xytext=(0, 8),
                    textcoords="offset points", ha="center", va="bottom", color=WHITE, fontsize=24)
    ax.set_xticks(range(2))
    ax.set_xticklabels(labels, fontsize=17, color=WHITE)
    ax.set_xlim(-0.6, 1.6)
    ax.set_ylim(0, ylim)
    print(save(fig, name + ("_4x5" if four_five else "") + ".png"))
