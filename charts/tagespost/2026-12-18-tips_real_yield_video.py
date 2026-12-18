"""Tagespost 2026-12-18: 10-year TIPS real yield since 2003 (animated, 4:5).

Data: FRED DFII10 (Market Yield on U.S. Treasury Securities at 10-Year Constant Maturity,
Quoted on an Investment Basis, Inflation-Indexed), daily, mirrored in data/fred/DFII10.csv.
Output: posts/2026-12/2026-12-18-tips_real_yield_4x5.mp4
Usage: python charts/tagespost/2026-12-18-tips_real_yield_video.py [preview|stats]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from data import fred
from video import line_video

s = fred("DFII10")
end, last = s.index[-1], s.iloc[-1]
before = s[s.index < "2026-01-01"]
prev_hi = before[before >= last]
y2026 = s.loc["2026"]
first_2026 = y2026[y2026 >= last].index[0]
mid = s.loc["2009-01-01":"2025-12-31"]

print(f"Period {s.index[0]:%Y-%m-%d} to {end:%Y-%m-%d}; latest {last:.2f}% on {end:%Y-%m-%d}")
print(f"Last day before 2026 at or above {last:.2f}%: {prev_hi.index[-1]:%Y-%m-%d} ({prev_hi.iloc[-1]:.2f}%)")
print(f"Max 2009-2025: {mid.max():.2f}% on {mid.idxmax():%Y-%m-%d}")
print(f"First day in 2026 at or above {last:.2f}%: {first_2026:%Y-%m-%d}; 2026 high {y2026.max():.2f}% on {y2026.idxmax():%Y-%m-%d}")
print(f"2021: min {s.loc['2021'].min():.2f}% on {s.loc['2021'].idxmin():%Y-%m-%d}, max {s.loc['2021'].max():.2f}%, "
      f"all below zero: {(s.loc['2021'] < 0).all()}")
if "stats" in sys.argv:
    sys.exit()

preview = [0.5, 5.0, 9.5, 12.5] if "preview" in sys.argv else None
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12",
                   "2026-12-18-tips_real_yield_4x5.mp4")
print(line_video(
    s, out, fmt="4x5",
    title=["Inflation-protected bonds", "pay 2.8% above inflation"],
    subtitle="10-year TIPS yield after inflation, %, daily",
    source=f"Source: FRED (DFII10), daily, {s.index[0]:%b %-d, %Y} to {end:%b %-d, %Y}. Before taxes and costs.",
    main_label=f"{last:.2f}%\n{end:%b %-d}",
    caption="In 2021 the same bond paid less than inflation.",
    value_format=lambda v: f"{v:.1f}%",
    yticks=[-1, 0, 1, 2, 3, 4], ylim=(-1.6, 4.0), year_step=5,
    preview=preview,
))
