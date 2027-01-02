"""Performance chart for Meridian, Gravity and Value Select.

Reads a public track_record.json (fields as_of, go_live, benchmark, optional
benchmark_c, series with d, s, b and optional c) and draws the live period
only: everything after go_live, indexed to 100 at go_live. Backtest data is
never shown. Format 4:5 (1080 x 1350 px).

python charts/performance.py meridian
python charts/performance.py gravity
python charts/performance.py value-select
"""
import json
import os
import sys
import urllib.request

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from accelith_style import GOLD, MUTED, NAVY, SANS, SERIF, STEEL, WHITE  # noqa: E402

PRODUCTS = {
    "meridian": dict(name="Meridian", url="https://raw.githubusercontent.com/andreas302302/meridian-public/main/track_record.json"),
    "gravity": dict(name="Gravity", url="https://raw.githubusercontent.com/andreas302302/gravity-public/main/track_record.json"),
    "value-select": dict(name="Value Select", url="https://raw.githubusercontent.com/andreas302302/value-select-public/main/track_record.json"),
}
LIGHT = "#C5D0DE"  # second benchmark line, light steel
LABEL_MARGIN = 0.04  # free space to the right of the end labels, share of figure width


def load(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def live_frame(tr):
    """Live period only, indexed to 100 at go_live (the last backtest point)."""
    df = pd.DataFrame(tr["series"])
    df["d"] = pd.to_datetime(df["d"])
    df = df.set_index("d").sort_index()
    go_live = pd.Timestamp(tr["go_live"])
    base = df.loc[:go_live].iloc[-1]
    live = df.loc[base.name:]
    return live / base * 100, base.name


def pct(v):
    return f"{v - 100:+.1f}%"


def chart(product, out=None, as_of=None):
    p = PRODUCTS[product]
    tr = load(p["url"])
    live, start = live_frame(tr)
    if as_of:
        live = live.loc[:pd.Timestamp(as_of)]
    end = live.index[-1]
    lines = [("s", p["name"], GOLD, 4.0)]
    lines.append(("b", tr["benchmark"], MUTED, 3.0))
    if "c" in live.columns and tr.get("benchmark_c"):
        lines.append(("c", tr["benchmark_c"], LIGHT, 2.5))

    fig = plt.figure(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax = fig.add_axes([0.11, 0.20, 0.64, 0.52])
    ax.set_facecolor(NAVY)
    live_since = pd.Timestamp(tr.get("live_since", tr["go_live"]))
    fig.text(0.07, 0.945, "A C C E L I T H", fontsize=14, color=MUTED, family=SERIF)
    fig.text(0.07, 0.865, f"{p['name']} since going live", fontsize=40, color=WHITE, family=SERIF)
    fig.text(0.07, 0.815, f"Live since {live_since:%B} {live_since.day}, {live_since:%Y}, indexed to 100",
             fontsize=19, color=MUTED, family=SANS)
    fig.text(0.07, 0.055,
             f"Source: Accelith track record, live data as of {end:%B} {end.day}, {end:%Y}. "
             "Before transaction costs, taxes and fees.",
             fontsize=13, color=STEEL, family=SANS)
    fig.text(0.07, 0.03, "Past performance is not a reliable indicator of future results. "
             "Full track record: accelith.com", fontsize=13, color=STEEL, family=SANS)

    ends = []
    for col, label, color, lw in lines:
        ax.plot(live.index, live[col], color=color, lw=lw, solid_capstyle="round")
        ax.scatter([end], [live[col].iloc[-1]], color=color, s=70, zorder=3, clip_on=False)
        ends.append([live[col].iloc[-1], f"{label} {pct(live[col].iloc[-1])}", color])
    # keep end labels apart
    ends.sort(key=lambda e: e[0])
    lo, hi = live[[c for c, *_ in lines]].min().min(), live[[c for c, *_ in lines]].max().max()
    span = max(hi - lo, 1.0)
    gap = span * 0.07
    for i in range(1, len(ends)):
        if ends[i][0] - ends[i - 1][0] < gap:
            ends[i][0] = ends[i - 1][0] + gap
    notes = [ax.annotate(text, (end, y), xytext=(14, 0), textcoords="offset points", va="center",
                         color=color, fontsize=21, annotation_clip=False) for y, text, color in ends]

    ax.axhline(100, color=STEEL, lw=1, alpha=0.6)
    ax.set_ylim(lo - span * 0.15, hi + span * 0.15)
    ax.set_xlim(start, end)
    days = (end - start).days
    if days <= 120:
        ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO, interval=2 if days > 45 else 1))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %-d"))
    else:
        # at most about five month labels, always on the same calendar months
        step = next((m for m in (1, 2, 3, 6) if days / 30.4 / m <= 5), 12)
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=range(1, 13, step)))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=16, length=0)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)

    # long end labels: narrow the plot until they fit, otherwise keep the layout
    fig.canvas.draw()
    overhang = max(n.get_window_extent().x1 for n in notes) / fig.bbox.width - (1 - LABEL_MARGIN)
    if overhang > 0:
        box = ax.get_position()
        ax.set_position([box.x0, box.y0, box.width - overhang, box.height])

    out = out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output",
                              f"performance_{product}_{end:%Y-%m-%d}.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, facecolor=NAVY)
    plt.close(fig)
    print(f"{p['name']} live from {start:%Y-%m-%d} to {end:%Y-%m-%d}: "
          + ", ".join(f"{label} {pct(live[col].iloc[-1])}" for col, label, *_ in lines))
    return out


if __name__ == "__main__":
    print(chart(sys.argv[1] if len(sys.argv) > 1 else "meridian",
                as_of=sys.argv[2] if len(sys.argv) > 2 else None))
