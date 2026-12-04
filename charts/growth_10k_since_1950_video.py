"""Animated version: what $10,000 in US stocks became since 1950.

python charts/growth_10k_since_1950_video.py [4x5|9x16|16x9] [preview]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from data import shiller
from video import line_video, usd

fmt = sys.argv[1] if len(sys.argv) > 1 else "4x5"
preview = [0.5, 5.0, 9.5, 12.0, 15.5] if "preview" in sys.argv else None

d = shiller().loc["1950-01":].dropna(subset=["Dividend"])
p, div, cpi = d["SP500"], d["Dividend"], d["Consumer Price Index"]
nominal = 10000 * ((p + div / 12) / p.shift(1)).fillna(1).cumprod()
real = nominal * cpi.iloc[0] / cpi  # value in 1950 dollars
end = d.index[-1]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output",
                   f"growth_10k_since_1950_{fmt}.mp4")
print(line_video(
    nominal, out, fmt=fmt, log=True,
    title=["What $10,000 in US stocks", "became since 1950"],
    subtitle="S&P 500, dividends reinvested, log scale",
    source=f"Source: Robert Shiller, Jan 1950 to {end:%b %Y}. Before taxes and costs.",
    main_label=f"{usd(nominal.iloc[-1])}\nnominal",
    second=real, second_label=f"{usd(real.iloc[-1])}\nin 1950\ndollars",
    caption="The lower line shows the same result in 1950 dollars.",
    yticks=[1e4, 1e5, 1e6, 1e7, 1e8], ylim=(5e3, 2e8),
    preview=preview,
))
