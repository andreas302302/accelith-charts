"""Tagespost 2026-12-26: two savers, $500 a month into SPY.
Saver A buys from Jan 1994 to Dec 2003 (120 months, $60,000), then stops and holds.
Saver B buys from Jan 2004 to Dec 2026 (276 months, $138,000).
Values at the latest close (animated, 4:5).

Data: Yahoo Finance, SPY daily AdjClose (adjusted for dividends, i.e. dividends
reinvested), data/yahoo/spy.csv. Each buy at the close of the first trading day of
the month. Nominal dollars, before taxes and costs (fund expense ratio is inside
the price; no trading costs, no taxes).
Output: posts/2026-12/2026-12-26-early_vs_late_saver_4x5.mp4 (video, all channels)
Usage: python charts/tagespost/2026-12-26-early_vs_late_saver_video.py [preview|stats]
"""
import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
import pandas as pd
from data import yahoo
from video import line_video

px = yahoo("spy")["AdjClose"].loc[:"2026-12-24"]
first = px.groupby(px.index.to_period("M")).head(1)  # first trading day of each month
end_date, end = px.index[-1], px.iloc[-1]


def account(a, b):
    buys = first.loc[a:b]
    shares = pd.Series(500 / buys.values, index=buys.index).reindex(px.index, fill_value=0).cumsum()
    val = (shares * px).loc[buys.index[0]:]
    return buys, val


buys_a, val_a = account("1994-01", "2003-12")
buys_b, val_b = account("2004-01", "2026-12")
paid_a, paid_b = 500 * len(buys_a), 500 * len(buys_b)
print(f"Saver A: {len(buys_a)} buys {buys_a.index[0].date()} to {buys_a.index[-1].date()}, paid ${paid_a:,}")
print(f"Saver B: {len(buys_b)} buys {buys_b.index[0].date()} to {buys_b.index[-1].date()}, paid ${paid_b:,}")
print(f"Value on {end_date.date()} (SPY AdjClose {end:.2f}): A ${val_a.iloc[-1]:,.0f}, B ${val_b.iloc[-1]:,.0f}")
print(f"B paid {paid_b / paid_a:.2f}x as much as A")
# setbacks on the way
dd_a = (val_a.loc["2004":] / val_a.loc["2004":].cummax() - 1).min()
print(f"A, after last buy: max drawdown {dd_a:.1%}")
a_2002 = val_a.loc["2002-10"].min()
print(f"A value low in Oct 2002: ${a_2002:,.0f} after ${500 * len(buys_a.loc[:'2002-10']):,} paid in")
b09 = val_b.loc["2009-03"].min()
print(f"B value low in Mar 2009: ${b09:,.0f} after ${500 * len(buys_b.loc[:'2009-03']):,} paid in")
if "stats" in sys.argv:
    sys.exit()


def k(v):
    return "$0" if v == 0 else f"${v / 1000:,.0f}K"


# month-end points for a smooth animation, plus the latest close
ma = pd.concat([val_a.resample("ME").last().iloc[:-1], val_a.iloc[-1:]])
mb = pd.concat([val_b.resample("ME").last().iloc[:-1], val_b.iloc[-1:]])
preview = [0.5, 5.0, 9.5, 12.0, 15.5] if "preview" in sys.argv else None
out = os.path.join(ROOT, "posts", "2026-12", "2026-12-26-early_vs_late_saver_4x5.mp4")
print(line_video(
    ma, out, fmt="4x5",
    title=["Save early and stop,", "or start later and keep going"],
    subtitle="$500 a month into SPY, an S&P 500 fund, dividends reinvested",
    source=(f"Source: Yahoo Finance, SPY, monthly buys, data as of {end_date:%b %-d, %Y}. "
            "Nominal, before taxes and costs."),
    main_label=f"{k(val_a.iloc[-1])}\nSaver A",
    second=mb, second_label=f"{k(val_b.iloc[-1])}\nSaver B",
    caption=rf"A paid in \${paid_a:,} (1994 to 2003), B \${paid_b:,} (2004 to 2026).",
    value_format=k,
    yticks=[0, 200e3, 400e3, 600e3, 800e3, 1000e3], ylim=(0, 1050e3),
    preview=preview,
))
