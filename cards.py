"""Accelith cards for social posts (daily post, research posts, quotes, personal notes).

A card carries one checked key figure or one sentence, plus the source.
Format 4:5, 1080 x 1350 px, CI colors and fonts from accelith_style.

Usage:
    python cards.py --figure "62%" \
        --text "of US households own stocks, directly or through funds." \
        --source "Source: Federal Reserve, Survey of Consumer Finances 2022" \
        --out posts/2026-12/2026-12-05-household_stocks.png
"""
import argparse
import os
import textwrap

import matplotlib.pyplot as plt

from accelith_style import GOLD, MUTED, NAVY, SANS, SERIF, STEEL, WHITE

W, H, DPI = 10.8, 13.5, 100
LEFT = 0.09


def card(text, source, out, figure=None, kicker=None):
    """Draw a card and save it as PNG.

    figure: optional key figure in gold (e.g. "$3.3M", "62%").
    kicker: optional short line above the figure (e.g. "Since 1950").
    """
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(NAVY)

    fig.text(LEFT, 0.93, "A C C E L I T H", fontsize=20, color=MUTED, family=SERIF)
    fig.add_artist(plt.Line2D([LEFT, LEFT + 0.08], [0.905, 0.905], color=GOLD, lw=2.5))

    y = 0.72
    if kicker:
        fig.text(LEFT, y + 0.07, kicker, fontsize=26, color=MUTED, family=SANS)
    if figure:
        fig.text(LEFT, y - 0.07, figure, fontsize=150, color=GOLD, family=SANS)
        # Text next to a key figure contains numbers: DM Sans per CI.
        y, width, size, family = 0.56, 36, 38, SANS
    else:
        # Quotes and personal notes: Playfair Display.
        y, width, size, family = 0.75, 26, 54, SERIF

    body = "\n".join(textwrap.wrap(text, width=width))
    fig.text(LEFT, y, body, fontsize=size, color=WHITE, family=family,
             va="top", linespacing=1.35)

    src = "\n".join(textwrap.wrap(source, width=58))
    fig.text(LEFT, 0.06, src, fontsize=19, color=STEEL, family=SANS,
             va="bottom", linespacing=1.4)

    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    fig.savefig(out, facecolor=NAVY)
    plt.close(fig)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--text", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--figure")
    p.add_argument("--kicker")
    a = p.parse_args()
    print(card(a.text, a.source, a.out, a.figure, a.kicker))
