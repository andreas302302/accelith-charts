"""Tagespost 2026-12-11: the S&P 500 fell 2.9% on Dec 10, 2026; what $100 in stocks vs.
10-year Treasuries became from 1928 to 2025.

Data: Aswath Damodaran, Historical Returns on Stocks, Bonds and Bills (histretSP.xls,
updated January 2026), columns "S&P 500 (includes dividends)" and "US T. Bond (10-year)",
mirrored in data/damodaran. Daily drop: Yahoo Finance ^GSPC price index (data/yahoo/spx.csv).
Output: posts/2026-12/2026-12-11-price_of_returns_4x5.mp4 (video, all channels)
Usage: python charts/tagespost/2026-12-11-price_of_returns.py [preview]
"""
import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
import numpy as np
import pandas as pd
from data import damodaran_path, yahoo
from video import line_video

# Daily drop on Dec 10, 2026 and its rank within 2026
spx = yahoo("spx")["Close"]
d = spx.pct_change().loc["2026"]
print("S&P 500 2026-12-09 close", round(spx.loc["2026-12-09"], 2), "2026-12-10 close", round(spx.loc["2026-12-10"], 2))
print("Change 2026-12-10: %.2f%%" % (d.loc["2026-12-10"] * 100))
print("Five largest daily declines 2026:", (d.nsmallest(5) * 100).round(2).to_dict())
print("Rank of Dec 10 among 2026 declines:", int((d < d.loc["2026-12-10"]).sum()) + 1)

raw = pd.read_excel(damodaran_path("histretSP.xls"), sheet_name="Returns by year", header=None)
hdr = raw.index[raw[0].astype(str).str.strip() == "Year"][0]
assert str(raw.iloc[hdr, 1]).startswith("S&P 500 (includes dividends)")
assert str(raw.iloc[hdr, 4]).startswith("US T. Bond")
rows = raw.iloc[hdr + 1:]
rows = rows[pd.to_numeric(rows[0], errors="coerce").notna()]
yrs = rows[0].astype(int).values
stocks = pd.Series(rows[1].astype(float).values, index=yrs).loc[:2025]
bonds = pd.Series(rows[4].astype(float).values, index=yrs).loc[:2025]
assert stocks.index[0] == 1928 and len(stocks) == 98


def path(r):
    v = 100 * np.cumprod(1 + r.values)
    idx = pd.to_datetime([f"{y}-12-31" for y in r.index])
    return pd.concat([pd.Series([100.0], index=[pd.Timestamp("1927-12-31")]), pd.Series(v, index=idx)])


S, B = path(stocks), path(bonds)
neg = int((stocks < 0).sum())
print(f"$100 at start of 1928, end of 2025: stocks ${S.iloc[-1]:,.2f}, 10-yr Treasuries ${B.iloc[-1]:,.2f}")
print(f"Ratio stocks/bonds: {S.iloc[-1]/B.iloc[-1]:.0f}x")
print(f"CAGR stocks {((S.iloc[-1]/100)**(1/98)-1)*100:.2f}%, bonds {((B.iloc[-1]/100)**(1/98)-1)*100:.2f}%")
print(f"Years with negative stock return: {neg} of {len(stocks)}:", list(stocks[stocks < 0].index))
# Robustness: HTML page shows 2025 = 17.78% (stocks) and 7.80% (bonds)
s2 = stocks.copy(); s2.loc[2025] = 0.1778
b2 = bonds.copy(); b2.loc[2025] = 0.0780
print(f"With HTML 2025 values: stocks ${100*np.prod(1+s2):,.2f}, bonds ${100*np.prod(1+b2):,.2f}")

preview = [0.5, 5.0, 9.5, 12.0, 15.5] if "preview" in sys.argv else None
out = os.path.join(ROOT, "posts", "2026-12", "2026-12-11-price_of_returns_4x5.mp4")
res = line_video(
    S, out, fmt="4x5", log=True,
    title=["$100 invested in 1928:", "stocks vs. Treasury bonds"],
    subtitle="Year-end value, dividends and interest reinvested, log scale",
    source="Source: Aswath Damodaran, NYU Stern, 1928 to 2025 (data as of Jan 2026). Nominal, before taxes and costs.",
    main_label="$1.16M\nS&P 500",
    second=B, second_label="$8K\n10-yr\nTreasuries",
    caption=f"Stocks lost money in {neg} of these 98 years.",
    yticks=[1e2, 1e3, 1e4, 1e5, 1e6], ylim=(40, 4e6),
    preview=preview,
)
print(res)
