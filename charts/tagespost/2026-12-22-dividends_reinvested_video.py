"""Tagespost 2026-12-22: $10,000 in the S&P 500 since January 1970, price only vs. dividends reinvested (animated, 4:5).

Data: Robert Shiller, S&P 500 monthly (average of daily closes) and dividends (annual rate,
added as one twelfth per month), data/shiller/data.csv. Nominal dollars, before taxes and costs.
Output: posts/2026-12/2026-12-22-dividends_reinvested_4x5.mp4
Usage: python charts/tagespost/2026-12-22-dividends_reinvested_video.py [preview|stats]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from data import shiller
from video import line_video, usd

d = shiller().loc["1970-01":].dropna(subset=["Dividend"])
p, div = d["SP500"], d["Dividend"]
total = 10000 * ((p + div / 12) / p.shift(1)).fillna(1).cumprod()
price = 10000 * p / p.iloc[0]
start, end = d.index[0], d.index[-1]
years = (end - start).days / 365.25
dd = total / total.cummax() - 1
print(f"Start {start:%Y-%m}, end {end:%Y-%m}, {years:.2f} years")
print(f"Dividends reinvested: ${total.iloc[-1]:,.0f} ({(total.iloc[-1] / 1e4) ** (1 / years) - 1:.2%} a year)")
print(f"Price only:           ${price.iloc[-1]:,.0f} ({(price.iloc[-1] / 1e4) ** (1 / years) - 1:.2%} a year)")
print(f"Ratio {total.iloc[-1] / price.iloc[-1]:.2f}")
print(f"Largest drop (total, monthly avg) {dd.min():.1%} at {dd.idxmin():%Y-%m}")
if "stats" in sys.argv:
    sys.exit()

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12",
                   "2026-12-22-dividends_reinvested_4x5.mp4")
print(line_video(
    total, out, fmt="4x5", log=True,
    title=["What reinvested dividends", "added to $10,000"],
    subtitle=f"S&P 500, {start:%b %Y} to {end:%b %Y}, log scale",
    source=f"Source: Robert Shiller, data as of {end:%b %Y}. Nominal dollars. Before taxes and costs.",
    main_label=f"{usd(total.iloc[-1])}\ndividends\nreinvested",
    second=price, second_label=f"{usd(price.iloc[-1])}\nprice only",
    caption="The lower line shows the same $10,000 without dividends.",
    yticks=[1e4, 1e5, 1e6, 1e7], ylim=(5e3, 1e7),
    preview=[0.5, 5.0, 9.5, 12.5, 15.5] if "preview" in sys.argv else None,
))
