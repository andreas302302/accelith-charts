"""Generic line chart in Accelith CI from one or two mirrored series.

Used by the Tagespost task and for research posts when a topic matches a dataset in data/catalog.json.
Prints the last value of each line so the post text can quote it exactly.

Examples:
    python charts/series_line.py --fred DGS10 --start 2000-01-01 \
        --title "The 10-year Treasury yield since 2000" \
        --subtitle "Percent, daily" --label "10-year yield" --suffix "%" \
        --out posts/2026-12/2026-12-08-ten_year_yield.png

    python charts/series_line.py --fred DGS10 --fred2 DFII10 --start 2010-01-01 \
        --title "Nominal and real 10-year yields" --subtitle "Percent, daily" \
        --label "Nominal" --label2 "Real (TIPS)" --suffix "%" --out output/test.png

Options: --monthly averages daily data per month, --zero draws a line at 0
(useful for the yield curve), --format 16x9 (default) or 4x5.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import matplotlib.pyplot as plt
import pandas as pd

from accelith_style import GOLD, MUTED, NAVY, STEEL, canvas, label_end
from data import catalog, fred


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--fred", required=True)
    p.add_argument("--fred2")
    p.add_argument("--start", default="1990-01-01")
    p.add_argument("--end")
    p.add_argument("--title", required=True)
    p.add_argument("--subtitle", required=True)
    p.add_argument("--label", required=True)
    p.add_argument("--label2")
    p.add_argument("--suffix", default="")
    p.add_argument("--decimals", type=int, default=2)
    p.add_argument("--monthly", action="store_true")
    p.add_argument("--zero", action="store_true")
    p.add_argument("--format", choices=["16x9", "4x5"], default="16x9")
    p.add_argument("--out", required=True)
    a = p.parse_args()

    cat = catalog()

    def load(sid):
        s = fred(sid).loc[a.start:a.end]
        return s.resample("ME").mean().dropna() if a.monthly else s

    s1 = load(a.fred)
    s2 = load(a.fred2) if a.fred2 else None
    last = max(s1.index[-1], s2.index[-1]) if s2 is not None else s1.index[-1]
    # Actual last observation (monthly averages are stamped at month end)
    data_end = max(fred(i).loc[a.start:a.end].index[-1] for i in [a.fred] + ([a.fred2] if a.fred2 else []))
    ids = [a.fred] + ([a.fred2] if a.fred2 else [])
    src = "; ".join(f"{cat['fred/' + i]['title']} ({i})" for i in ids)
    origin = "; ".join(dict.fromkeys(cat["fred/" + i]["source"] for i in ids))
    source = f"Source: {origin}: {src}. Data through {data_end:%b %d, %Y}."

    if a.format == "4x5":
        import textwrap
        source = "\n".join(textwrap.wrap(source, 110))
    fig, ax = canvas(a.title, a.subtitle, source)
    if a.format == "4x5":
        fig.set_size_inches(10.8, 13.5)
        plt.subplots_adjust(left=0.1, right=0.78, top=0.78, bottom=0.12)
    if a.zero:
        ax.axhline(0, color=STEEL, lw=1.2)
    fmt = lambda v: f"{v:.{a.decimals}f}{a.suffix}"
    ax.plot(s1.index, s1, color=GOLD, lw=2.6)
    label_end(ax, s1, GOLD, f"{fmt(s1.iloc[-1])}\n{a.label}")
    print(f"{a.fred} last {'month ' if a.monthly else ''}{s1.index[-1]:%Y-%m-%d}: {s1.iloc[-1]} (data through {data_end:%Y-%m-%d})")
    if s2 is not None:
        ax.plot(s2.index, s2, color=MUTED, lw=2.2)
        label_end(ax, s2, MUTED, f"{fmt(s2.iloc[-1])}\n{a.label2 or a.fred2}")
        print(f"{a.fred2} last {s2.index[-1]:%Y-%m-%d}: {s2.iloc[-1]}")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}{a.suffix}"))
    ax.set_xlim(s1.index[0], last)

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    fig.savefig(a.out, facecolor=NAVY)
    print(a.out)


if __name__ == "__main__":
    main()
