"""Tagespost 2026-12-21: yield gap between US high-yield bonds and Treasuries (animated, 4:5).

Data: FRED BAMLH0A0HYM2 (ICE BofA US High Yield Index option-adjusted spread, daily close),
data/fred/BAMLH0A0HYM2.csv; S&P 500 price index (Yahoo Finance), data/yahoo/spx.csv.
Output: posts/2026-12/2026-12-21-junk_bond_gap_4x5.mp4
Usage: python charts/tagespost/2026-12-21-junk_bond_gap_video.py [preview|stats]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from data import fred, yahoo
from video import LAYOUTS, line_video

LAYOUTS["4x5"]["sub"] = 0.752  # two-line subtitle needs more room below the title

s = fred("BAMLH0A0HYM2")
spx = yahoo("spx")["Close"]
last, end = s.iloc[-1], s.index[-1]
low = s.loc["2026"]
high = s.loc["2026-09":]
print(f"Period {s.index[0]:%Y-%m-%d} to {end:%Y-%m-%d}, {len(s)} values")
print(f"2026 low {low.min():.2f} on {low.idxmin():%Y-%m-%d}; autumn high {high.max():.2f} on {high.idxmax():%Y-%m-%d}; latest {last:.2f}")
prev = s[(s >= high.max()) & (s.index < "2026-09-01")]
print(f"Last time at or above {high.max():.2f} before: {prev.index[-1]:%Y-%m-%d} ({prev.iloc[-1]:.2f})")
print(f"Period high {s.max():.2f} on {s.idxmax():%Y-%m-%d}")
print(f"S&P 500 record close {spx.max():.2f} on {spx.idxmax():%Y-%m-%d}; Dec 15 {spx['2026-12-15']:.2f} ({spx['2026-12-15'] / spx.max() - 1:.1%})")
print(f"Gap on {spx.idxmax():%Y-%m-%d}: {s[spx.idxmax()]:.2f}, on 2026-12-15: {s['2026-12-15']:.2f}")
if "stats" in sys.argv:
    sys.exit()

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12",
                   "2026-12-21-junk_bond_gap_4x5.mp4")
print(line_video(
    s, out, fmt="4x5",
    title=["Junk bonds pay 3.7 points", "more than Treasuries"],
    subtitle=f"Extra yield of US high-yield bonds over Treasuries,\nin percentage points, daily, {s.index[0]:%b %Y} to {end:%b %Y}",
    source=(f"Source: FRED (BAMLH0A0HYM2), ICE BofA US High Yield Index option-adjusted spread,\n"
            f"data through {end:%b %-d, %Y}."),
    main_label=f"{last:.1f}\n{end:%b %-d}",
    caption=(f"Low of 2026: {low.min():.1f} on {low.idxmin():%b %-d}. Recent high: {high.max():.1f} on {high.idxmax():%b %-d}.\n"
             "Extra yield is pay for extra risk."),
    value_format=lambda x: f"{x:.1f}",
    yticks=[2, 3, 4, 5], ylim=(1.7, 5.1), year_step=1,
    preview=[0.5, 6.0, 12.5] if "preview" in sys.argv else None,
))
