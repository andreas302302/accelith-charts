"""Tagespost 2026-12-24: PCE inflation 3.8% (BEA, Nov 2026); what $100 in US stocks vs.
3-month Treasury bills became after inflation from 1928 to 2025 (animated, 4:5).

Data: Aswath Damodaran, Historical Returns on Stocks, Bonds and Bills (histretSP.xls,
updated January 2026), sheet "Returns by year", block "Annual Real Returns":
"Inflation Rate", "S&P 500 (includes dividends)" and "3-month T. Bill (Real)", mirrored in
data/damodaran. Real values in 1928 dollars (CPI-adjusted), before taxes and costs.
Output: posts/2026-12/2026-12-24-cash_vs_stocks_real_4x5.mp4 (video, all channels)
Usage: python charts/tagespost/2026-12-24-cash_vs_stocks_real_video.py [preview|stats]
"""
import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
import numpy as np
import pandas as pd
from data import damodaran_path
from video import line_video, usd

raw = pd.read_excel(damodaran_path("histretSP.xls"), sheet_name="Returns by year", header=None)
hdr = raw.index[raw[0].astype(str).str.strip() == "Year"][0]
assert str(raw.iloc[hdr, 20]).startswith("Inflation Rate")
assert str(raw.iloc[hdr, 21]).startswith("S&P 500 (includes dividends)")
assert str(raw.iloc[hdr, 23]).startswith("3-month T. Bill (Real)")
rows = raw.iloc[hdr + 1:]
rows = rows[pd.to_numeric(rows[0], errors="coerce").notna()]
yrs = rows[0].astype(int).values
infl = pd.Series(rows[20].astype(float).values, index=yrs).loc[:2025]
stocks = pd.Series(rows[21].astype(float).values, index=yrs).loc[:2025]
bills = pd.Series(rows[23].astype(float).values, index=yrs).loc[:2025]
assert stocks.index[0] == 1928 and stocks.index[-1] == 2025 and len(stocks) == 98


def path(r):
    v = 100 * np.cumprod(1 + r.values)
    idx = pd.to_datetime([f"{y}-12-31" for y in r.index])
    return pd.concat([pd.Series([100.0], index=[pd.Timestamp("1927-12-31")]), pd.Series(v, index=idx)])


def geo(r):
    return np.prod(1 + r.values) ** (1 / len(r)) - 1


S, B = path(stocks), path(bills)
neg = int((stocks < 0).sum())
print(f"Period {stocks.index[0]} to {stocks.index[-1]}, {len(stocks)} years")
print(f"Inflation (CPI) per year: {geo(infl):.2%}")
print(f"Real return per year: S&P 500 incl. dividends {geo(stocks):.2%}, 3-month T-bills {geo(bills):.2%}")
print(f"$100 at start of 1928, end of 2025, in 1928 dollars: stocks ${S.iloc[-1]:,.0f}, T-bills ${B.iloc[-1]:,.0f}")
print(f"Check against sheet columns 28/30: {float(rows[28].iloc[-1]):,.0f}, {float(rows[30].iloc[-1]):,.0f}")
print(f"Years with negative real stock return: {neg} of {len(stocks)}")
print(f"Years with negative real T-bill return: {int((bills < 0).sum())} of {len(bills)}")
print(f"Largest real stock drawdown (year-end): {(S / S.cummax() - 1).min():.1%}")
if "stats" in sys.argv:
    sys.exit()

preview = [0.5, 5.0, 9.5, 12.0, 15.5] if "preview" in sys.argv else None
out = os.path.join(ROOT, "posts", "2026-12", "2026-12-24-cash_vs_stocks_real_4x5.mp4")
print(line_video(
    S, out, fmt="4x5", log=True,
    title=["$100 in 1928, after inflation:", "stocks vs. Treasury bills"],
    subtitle="Year-end value in 1928 dollars, dividends and interest reinvested, log scale",
    source="Source: Aswath Damodaran, NYU Stern, 1928 to 2025 (data as of Jan 2026). CPI-adjusted. Before taxes and costs.",
    main_label=f"{usd(S.iloc[-1])}\nS&P 500",
    second=B, second_label=f"${B.iloc[-1]:,.0f}\n3-month\nT-bills",
    caption=f"Stocks lost to inflation in {neg} of these 98 years.",
    yticks=[1e1, 1e2, 1e3, 1e4, 1e5], ylim=(20, 3e5),
    preview=preview,
))
