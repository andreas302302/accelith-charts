"""Animated: $10,000 in Berkshire Hathaway vs. the S&P 500, end of 1964 to end of 2024.

Data: table "Berkshire's Performance vs. the S&P 500" in the Berkshire Hathaway
2024 shareholder letter (annual % change; Berkshire = market value per share,
S&P 500 with dividends). 1965 and 1966 are fiscal years to Sep 30, 1967 covers
15 months to Dec 31, as footnoted in the letter.
The annual values are rounded to 0.1%, so compounding them misses the letter's
overall gains slightly (5,490,338% vs. 5,502,284% and 38,466% vs. 39,054%).
The small gap is spread evenly over the years (geometrically), so each path
starts at $10,000 and ends at the letter's overall gain.

python charts/buffett_berkshire_video.py [4x5|9x16|16x9] [preview]
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from video import line_video, usd  # noqa: E402

BRK = [49.5, -3.4, 13.3, 77.8, 19.4, -4.6, 80.5, 8.1, -2.5, -48.7, 2.5, 129.3, 46.8, 14.5, 102.5,
       32.8, 31.8, 38.4, 69.0, -2.7, 93.7, 14.2, 4.6, 59.3, 84.6, -23.1, 35.6, 29.8, 38.9, 25.0,
       57.4, 6.2, 34.9, 52.2, -19.9, 26.6, 6.5, -3.8, 15.8, 4.3, 0.8, 24.1, 28.7, -31.8, 2.7,
       21.4, -4.7, 16.8, 32.7, 27.0, -12.5, 23.4, 21.9, 2.8, 11.0, 2.4, 29.6, 4.0, 15.8, 25.5]
SPX = [10.0, -11.7, 30.9, 11.0, -8.4, 3.9, 14.6, 18.9, -14.8, -26.4, 37.2, 23.6, -7.4, 6.4, 18.2,
       32.3, -5.0, 21.4, 22.4, 6.1, 31.6, 18.6, 5.1, 16.6, 31.7, -3.1, 30.5, 7.6, 10.1, 1.3,
       37.6, 23.0, 33.4, 28.6, 21.0, -9.1, -11.9, -22.1, 28.7, 10.9, 4.9, 15.8, 5.5, -37.0, 26.5,
       15.1, 2.1, 16.0, 32.4, 13.7, 1.4, 12.0, 21.8, -4.4, 31.5, 18.4, 28.7, -18.1, 26.3, 25.0]
OVERALL = {"brk": 5502284, "spx": 39054}  # overall gain 1964-2024 in %, per the letter


def scaled(returns, overall):
    idx = pd.to_datetime([f"{y}-12-31" for y in range(1964, 2025)])
    v = [10000.0]
    for r in returns:
        v.append(v[-1] * (1 + r / 100))
    s = pd.Series(v, index=idx)
    target = 10000 * (1 + overall / 100)
    # spread the small rounding gap evenly over the years (geometric), start stays at $10,000
    k = (target / s.iloc[-1]) ** (1 / (len(s) - 1))
    return s * pd.Series([k ** i for i in range(len(s))], index=idx)


if __name__ == "__main__":
    fmt = sys.argv[1] if len(sys.argv) > 1 else "4x5"
    preview = [0.5, 5.0, 9.5, 12.0, 15.5] if "preview" in sys.argv else None
    brk, spx = scaled(BRK, OVERALL["brk"]), scaled(SPX, OVERALL["spx"])
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output",
                       f"buffett_berkshire_{fmt}.mp4")
    print(line_video(
        brk, out, fmt=fmt, log=True,
        title=["$10,000 with Warren Buffett", "since 1964"],
        subtitle="Berkshire Hathaway vs. S&P 500, log scale",
        source="Source: Berkshire Hathaway 2024 shareholder letter. S&P 500 with dividends, before taxes.",
        main_label=f"{usd(brk.iloc[-1])}\nBerkshire",
        second=spx, second_label=f"{usd(spx.iloc[-1])}\nS&P 500",
        caption="His advice for his own family: a very low-cost index fund.",
        yticks=[1e4, 1e5, 1e6, 1e7, 1e8, 1e9], ylim=(5e3, 2e9),
        preview=preview,
    ))
