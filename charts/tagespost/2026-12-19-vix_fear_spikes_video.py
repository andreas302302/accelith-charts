"""Tagespost 2026-12-19: VIX fear gauge since 1990 (animated, 4:5).

Data: FRED VIXCLS (CBOE Volatility Index, daily close), mirrored in data/fred/VIXCLS.csv;
S&P 500 price index (Yahoo Finance ^GSPC), data/yahoo/spx.csv, for the record check.
Output: posts/2026-12/2026-12-19-vix_fear_spikes_4x5.mp4
Usage: python charts/tagespost/2026-12-19-vix_fear_spikes_video.py [preview|stats]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from data import fred, yahoo
from video import line_video

v = fred("VIXCLS")
end, last = v.index[-1], v.iloc[-1]
nov = v.loc["2026-11"]
peak_day, peak = nov.idxmax(), nov.max()
y2026 = v.loc["2026"]

print(f"Period {v.index[0]:%Y-%m-%d} to {end:%Y-%m-%d}, {len(v)} closes")
print(f"Nov 2026 peak close {peak:.2f} on {peak_day:%Y-%m-%d}; 2026 max {y2026.max():.2f} on {y2026.idxmax():%Y-%m-%d}")
print(f"Latest close {last:.2f} on {end:%Y-%m-%d}; change from peak {last / peak - 1:+.1%}")
print(f"All-time max {v.max():.2f} on {v.idxmax():%Y-%m-%d}; 2008 max {v.loc['2008'].max():.2f}")
print(f"Mean {v.mean():.2f}, median {v.median():.2f}")

# Record check: after every VIX close above 35 before Nov 2026, did the S&P 500
# later close above its prior record (record as of that day)?
spx = yahoo("spx")["Close"]
ath = spx.cummax()
days = v[(v > 35) & (v.index < "2026-11-01")].index
missing = [d for d in days if not (spx[d:] > ath[:d].iloc[-1]).any()]
print(f"VIX closes above 35 before Nov 2026: {len(days)} days, first {days[0]:%Y-%m-%d}, last {days[-1]:%Y-%m-%d}")
print(f"Days without a later S&P 500 record close: {len(missing)}")
print(f"S&P 500 record close {spx.max():.2f} on {spx.idxmax():%Y-%m-%d}; latest {spx.iloc[-1]:.2f} on {spx.index[-1]:%Y-%m-%d}")
if "stats" in sys.argv:
    sys.exit()

preview = [0.5, 5.0, 9.5, 12.5] if "preview" in sys.argv else None
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12",
                   "2026-12-19-vix_fear_spikes_4x5.mp4")
print(line_video(
    v, out, fmt="4x5",
    title=["The fear gauge hit 35.9,", "then fell back to 20.4"],
    subtitle="VIX volatility index, daily close",
    source=f"Source: FRED (VIXCLS), Cboe, {v.index[0]:%b %-d, %Y} to {end:%b %-d, %Y}; S&P 500: Yahoo Finance.",
    main_label=f"{last:.1f}\n{end:%b %-d}",
    caption="Each earlier spike above 35 gave way to new S&P 500 records.",
    value_format=lambda x: f"{x:.0f}",
    yticks=[0, 20, 40, 60, 80], ylim=(0, 90), year_step=5,
    preview=preview,
))
