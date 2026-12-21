"""Tagespost 2026-12-21: $10,000 in the S&P 500 since China's Treasury holdings peaked (animated, 4:5).

Data: SPY AdjClose (Yahoo Finance, dividends reinvested, after fund expenses), data/yahoo/spy.csv.
China's holdings: US Treasury, TIC, Major Foreign Holders (end of month, billions of dollars):
Nov 2013 1,316.7 (peak, table mfhhis01), Oct 2026 558.7 (table slt_table5, released Dec 15, 2026).
They appear only as text; the animated line is SPY.
Output: posts/2026-12/2026-12-21-china_treasuries_4x5.mp4
Usage: python charts/tagespost/2026-12-21-china_treasuries_video.py [preview|stats]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from data import yahoo
from video import LAYOUTS, line_video

LAYOUTS["4x5"]["sub"] = 0.752  # two-line subtitle needs more room below the title

CHINA_PEAK, CHINA_NOW = 1316.7, 558.7
p = yahoo("spy")["AdjClose"].loc["2013-11-29":]
v = 10000 * p / p.iloc[0]
dd = v / v.cummax() - 1
print(f"Start {v.index[0]:%Y-%m-%d}, end {v.index[-1]:%Y-%m-%d}")
print(f"End value ${v.iloc[-1]:,.0f}, factor {v.iloc[-1] / 10000:.2f}")
print(f"Largest drop {dd.min():.1%} on {dd.idxmin():%Y-%m-%d}")
print(f"China: {CHINA_NOW / CHINA_PEAK:.1%} of the peak, change {CHINA_NOW / CHINA_PEAK - 1:.1%}")
if "stats" in sys.argv:
    sys.exit()

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12",
                   "2026-12-21-china_treasuries_4x5.mp4")
print(line_video(
    v, out, fmt="4x5",
    title=["Stocks grew fivefold while", "China cut its Treasuries"],
    subtitle=f"$10,000 in an S&P 500 fund (SPY), dividends reinvested,\n{v.index[0]:%b %-d, %Y} to {v.index[-1]:%b %-d, %Y}",
    source=("Source: Yahoo Finance (SPY); US Treasury, TIC (China, Nov 2013 and Oct 2026).\n"
            "After fund expenses, before taxes and other costs. Not adjusted for inflation."),
    main_label=f"${v.iloc[-1] / 1000:.0f}K\n{v.index[-1]:%b %Y}",
    caption=("China's Treasuries: \\$1,317B in Nov 2013, \\$559B in Oct 2026.\n"
             f"Biggest setback for the fund: down {-dd.min():.0%} in March 2020."),
    yticks=[0, 10000, 20000, 30000, 40000, 50000], ylim=(0, 58000), year_step=3,
    preview=[0.5, 6.0, 12.5] if "preview" in sys.argv else None,
))
