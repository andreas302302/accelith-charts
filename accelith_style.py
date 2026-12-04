"""Accelith chart template.

CI according to Notion "Accelith Brand und Typografie":
Navy #0D1F3C (background), Steel #5A7099, Muted Blue #8A9BB5, White,
accent Gold #C9A24D (charts only). Headings in Playfair Display,
numbers and labels in DM Sans. Format 16:9, 1600 x 900 px.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

_DIR = os.path.dirname(os.path.abspath(__file__))
_FONTS = os.path.join(_DIR, "fonts")
for _f in ("PlayfairDisplay.ttf", "DMSans.ttf"):
    fm.fontManager.addfont(os.path.join(_FONTS, _f))
SERIF = fm.FontProperties(fname=os.path.join(_FONTS, "PlayfairDisplay.ttf")).get_name()
SANS = fm.FontProperties(fname=os.path.join(_FONTS, "DMSans.ttf")).get_name()

NAVY = "#0D1F3C"
STEEL = "#5A7099"
MUTED = "#8A9BB5"
WHITE = "#FFFFFF"
GOLD = "#C9A24D"

plt.rcParams["font.family"] = SANS
OUTPUT = os.path.join(_DIR, "output")


def canvas(title, subtitle, source):
    """Return (fig, ax) with Accelith header, subtitle and source line."""
    fig, ax = plt.subplots(figsize=(16, 9), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    fig.text(0.06, 0.935, "A C C E L I T H", fontsize=13, color=MUTED, family=SERIF)
    fig.text(0.06, 0.86, title, fontsize=34, color=WHITE, family=SERIF)
    fig.text(0.06, 0.815, subtitle, fontsize=17, color=MUTED)
    fig.text(0.06, 0.035, source, fontsize=11.5, color=STEEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=14, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.08, right=0.86, top=0.76, bottom=0.11)
    return fig, ax


def label_end(ax, series, color, text):
    """Mark the last point of a line and write value and label next to it."""
    ax.scatter([series.index[-1]], [series.iloc[-1]], color=color, s=60, zorder=3)
    ax.annotate(text, (series.index[-1], series.iloc[-1]), xytext=(14, 0),
                textcoords="offset points", va="center", color=color,
                fontsize=17, annotation_clip=False)


def save(fig, name):
    os.makedirs(OUTPUT, exist_ok=True)
    path = os.path.join(OUTPUT, name)
    fig.savefig(path, facecolor=NAVY)
    return path
