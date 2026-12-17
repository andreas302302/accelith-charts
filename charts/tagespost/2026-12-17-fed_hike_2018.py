"""Tagespost 2026-12-17: the Fed hiked into the late-2018 sell-off, the S&P 500 recovered by April 2019.

Data: Yahoo Finance, S&P 500 index (^GSPC) daily close, price only, mirrored in data/yahoo/spx.csv.
Fed decision: FOMC statement of Dec 19, 2018 (target range raised to 2.25% to 2.50%).
Output: posts/2026-12/2026-12-17-fed_hike_2018_4x5.mp4 (4:5, all channels incl. Instagram)
Usage: python charts/tagespost/2026-12-17-fed_hike_2018.py [preview]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import pandas as pd
import matplotlib.dates as mdates
from data import yahoo
import video
from video import line_video

c = yahoo("spx")["Close"]
w = c.loc["2018-08-01":"2019-04-30"]
rec_date = c.loc["2018-01-01":"2018-12-31"].idxmax()
rec = c.loc[rec_date]
hike = c.loc["2018-12-19"]
low_date = c.loc["2018-12-19":"2019-12-31"].idxmin()
low = c.loc[low_date]
after = c.loc[low_date:]
nh_date = after[after > rec].index[0]
td_after_hike = len(c.loc["2018-12-20":low_date])
print(f"2018 record close {rec_date:%Y-%m-%d}: {rec:.2f}")
print(f"Close on hike day 2018-12-19: {hike:.2f} ({(hike/rec-1)*100:.1f}% vs record)")
print(f"Low close {low_date:%Y-%m-%d}: {low:.2f} = {(low/rec-1)*100:.2f}% vs record, {td_after_hike} trading days after the hike")
print(f"First close above the record: {nh_date:%Y-%m-%d} at {c.loc[nh_date]:.2f}")

record_line = pd.Series(rec, index=w.loc[:"2019-01-25"].index)

# Month ticks instead of year ticks for a nine-month window.
_DF = mdates.DateFormatter
video.mdates.YearLocator = lambda step: mdates.MonthLocator(bymonth=[8, 10, 12, 2, 4])
video.mdates.DateFormatter = lambda fmt: _DF("%b '%y")

preview = [0.5, 5.0, 8.0, 10.0, 12.6, 15.5] if "preview" in sys.argv else None
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12",
                   "2026-12-17-fed_hike_2018_4x5.mp4")
print(line_video(
    w, out, fmt="4x5",
    title=["The Fed hiked into", "the 2018 sell-off"],
    subtitle="S&P 500 daily close, price only, Aug 2018 to Apr 2019",
    source=f"Source: Yahoo Finance (S&P 500 index); Federal Reserve, Dec 19, 2018. Before taxes and costs.",
    main_label=f"{c.loc[nh_date]:,.0f}\nnew high\n{nh_date:%b %-d, %Y}",
    second=record_line, second_label=f"{rec:,.0f}\nSep 2018\nrecord",
    caption=f"Fed hike Dec 19. Dec 24: {(1-low/rec)*100:.1f}% below the record.",
    value_format=lambda v: f"{v:,.0f}",
    yticks=[2300, 2500, 2700, 2900], ylim=(2250, 3000),
    preview=preview,
))
