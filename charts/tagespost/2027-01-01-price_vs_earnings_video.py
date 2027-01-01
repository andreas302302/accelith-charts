"""Marktthema 2027-01-01: S&P 500 price vs. earnings per share since January 1950 (animated, 4:5).

Data: Robert Shiller, S&P 500 monthly (average of daily closes) and earnings per share
(trailing twelve months, monthly interpolation), data/shiller/data.csv. Nominal, price only.
Both series indexed to 1 in January 1950.
Output: posts/2027-01/2027-01-01-price_vs_earnings_4x5.mp4
Usage: python charts/tagespost/2027-01-01-price_vs_earnings_video.py [preview|stats]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from data import shiller
from video import line_video

d = shiller().loc["1950-01":].dropna(subset=["Earnings"])
p, e = d["SP500"], d["Earnings"]
price = p / p.iloc[0]
earn = e / e.iloc[0]
start, end = d.index[0], d.index[-1]
years = (end.year - start.year) + (end.month - start.month) / 12
pe = p / e
print(f"Start {start:%Y-%m}, end {end:%Y-%m}, {years:.2f} years")
print(f"Price:    {p.iloc[0]:.2f} -> {p.iloc[-1]:.2f}, {price.iloc[-1]:.1f}x, {price.iloc[-1] ** (1 / years) - 1:.2%} a year")
print(f"Earnings: {e.iloc[0]:.4f} -> {e.iloc[-1]:.4f}, {earn.iloc[-1]:.1f}x, {earn.iloc[-1] ** (1 / years) - 1:.2%} a year")
print(f"P/E (price / trailing earnings): {pe.iloc[0]:.1f} -> {pe.iloc[-1]:.1f}, "
      f"implied {(pe.iloc[-1] / pe.iloc[0]) ** (1 / years) - 1:.2%} a year")
print(f"P/E Sep 2025 {pe.loc['2025-09-01']:.1f}, Sep 2026 {pe.loc['2026-09-01']:.1f}")
print(f"Earnings Sep 2025 to Sep 2026 {e.loc['2026-09-01'] / e.loc['2025-09-01'] - 1:.1%}, "
      f"price {p.loc['2026-09-01'] / p.loc['2025-09-01'] - 1:.1%}")
if "stats" in sys.argv:
    sys.exit()


def mult(v):
    return f"{v:,.0f}x" if v >= 10 else f"{v:.1f}x".replace(".0x", "x")


out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2027-01",
                   "2027-01-01-price_vs_earnings_4x5.mp4")
print(line_video(
    price, out, fmt="4x5", log=True, value_format=mult,
    title=["S&P 500: prices grew", "faster than profits"],
    subtitle=f"Price vs. earnings per share since {start:%Y}, log scale",
    source=f"Source: Robert Shiller, monthly data, {start:%b %Y} to {end:%b %Y}. Nominal, price only.",
    main_label=f"{price.iloc[-1]:.0f}x\nprice",
    second=earn, second_label=f"{earn.iloc[-1]:.0f}x\nearnings",
    caption="The gap: a higher price paid per dollar of profit.",
    yticks=[1, 10, 100, 1000], ylim=(0.5, 1500),
    preview=[0.5, 5.0, 9.5, 12.5, 15.5] if "preview" in sys.argv else None,
))
