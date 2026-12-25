"""Tagespost 2026-12-25: S&P 500 fell 11.8% from its Oct 6, 2026 record close to the
Dec 15 low, then rose 7.8% by Dec 24 (animated, 4:5).

Data: Yahoo Finance, S&P 500 index (^GSPC), daily closing prices (price index, without
dividends), data/yahoo/spx.csv. Before taxes and costs.
Output: posts/2026-12/2026-12-25-rebound_after_low_4x5.mp4 (video, all channels)
Usage: python charts/tagespost/2026-12-25-rebound_after_low_video.py [preview|stats]
"""
import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
import types
import matplotlib.dates as _md
import video
from data import yahoo
from video import line_video

s = yahoo("spx")["Close"].loc[:"2026-12-24"]
rec_date = s.loc["2026-09-01":].idxmax()
rec = s[rec_date]
low_date = s.loc[rec_date:].idxmin()
low = s[low_date]
end_date = s.index[-1]
end = s.iloc[-1]
assert rec_date == s.loc[:end_date].idxmax(), "record must be the all-time high close"
days = len(s.loc[low_date:]) - 1
drop = low / rec - 1
reb = end / low - 1
share = (end - low) / (rec - low)
print(f"Record close {rec_date.date()}: {rec:,.2f}")
print(f"Low close {low_date.date()}: {low:,.2f}, drop {drop:.2%}")
print(f"Close {end_date.date()}: {end:,.2f}, rebound from low {reb:.2%} in {days} trading days")
print(f"Share of drop recovered: {share:.1%}; still {end / rec - 1:.2%} below record")
if "stats" in sys.argv:
    sys.exit()

# Monthly axis for a short daily series (video.py is built for yearly axes).
shim = types.SimpleNamespace(**{k: getattr(_md, k) for k in dir(_md) if not k.startswith("_")})
shim.YearLocator = lambda step=1: _md.MonthLocator()
shim.DateFormatter = lambda fmt: _md.DateFormatter("%b")
video.mdates = shim

main = s.loc["2026-09-01":]
preview = [0.5, 5.0, 9.5, 12.0] if "preview" in sys.argv else None
out = os.path.join(ROOT, "posts", "2026-12", "2026-12-25-rebound_after_low_4x5.mp4")
print(line_video(
    main, out, fmt="4x5",
    title=["S&P 500: down 11.8%,", "then up 7.8% from the low"],
    subtitle="Daily close, Sep 1 to Dec 24, 2026, price index",
    source="Source: Yahoo Finance, S&P 500 (^GSPC), data as of Dec 24, 2026. Price only, before taxes and costs.",
    main_label=f"{end:,.0f}\nDec 24",
    caption=f"Record Oct 6, low Dec 15, then {days} trading days of rebound.",
    value_format=lambda v: f"{v:,.0f}",
    yticks=[6800, 7000, 7200, 7400, 7600, 7800], ylim=(6750, 7950),
    preview=preview,
))
