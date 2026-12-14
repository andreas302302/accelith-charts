"""Tagespost 2026-12-14: $10,000 in the S&P 500 (SPY, dividends reinvested) since the
10-year minus 2-year Treasury spread turned negative on July 6, 2022.

Data: Yahoo Finance SPY AdjClose (dividends reinvested), FRED T10Y2Y, both mirrored in data/.
Prints the numbers used in the post text.
Usage: python charts/tagespost/2026-12-14-curve_inversion.py [preview]
Output: posts/2026-12/2026-12-14-curve_inversion_4x5.mp4 (4:5, all channels)
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from data import fred, yahoo
from video import line_video, usd

curve = fred("T10Y2Y")
# start of the continuous inversion: first day of the longest negative run since 2022
neg = curve["2022-06-01":] < 0
start = neg[neg].index[0]
assert str(start.date()) == "2022-07-06", start
# continuous run end (last negative day before the first non-negative reading)
after = curve[start:]
run_end = after[after >= 0].index[0]
print("curve latest", curve.index[-1].date(), curve.iloc[-1])
print("inversion start", start.date(), "first non-negative", run_end.date())

spy = yahoo("spy")["AdjClose"]
seg = spy[start:]
growth = 10000 * seg / seg.iloc[0]
print("SPY start", seg.index[0].date(), seg.iloc[0], "end", seg.index[-1].date(), seg.iloc[-1])
print("total return %.2f%%" % ((seg.iloc[-1] / seg.iloc[0] - 1) * 100))
print("end value", round(growth.iloc[-1], 0))
print("highest value", round(growth.max(), 0), growth.idxmax().date())
print("lowest value", round(growth.min(), 0), growth.idxmin().date())

preview = [0.5, 5.0, 9.5, 12.5] if "preview" in sys.argv else None
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12",
                   "2026-12-14-curve_inversion_4x5.mp4")
end = seg.index[-1]
print(line_video(
    growth, out, fmt="4x5",
    title=["$10,000 in the S&P 500", "since the curve inverted"],
    subtitle="10-year minus 2-year Treasury yield turned negative on Jul 6, 2022",
    source=f"Source: Yahoo Finance (SPY, dividends reinvested), FRED. Jul 6, 2022 to {end:%b %-d, %Y}. Before taxes and costs.",
    main_label=f"${growth.iloc[-1]:,.0f}",
    caption="The curve stayed inverted until August 2024.",
    yticks=[8000, 12000, 16000, 20000, 24000], ylim=(7000, 25000), year_step=1,
    preview=preview,
))
