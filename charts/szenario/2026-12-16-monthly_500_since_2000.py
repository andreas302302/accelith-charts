"""Scenario post 2026-12-16: $500 a month into an S&P 500 fund, starting at the
dot-com peak (January 2000).

Data: SPDR S&P 500 ETF (SPY), daily AdjClose from Yahoo Finance (dividends
reinvested, fund fee included, before taxes and trading costs); CPI from FRED
(CPIAUCSL) for the inflation figures.
Rule: buy $500 at the close of the first trading day of every month,
January 2000 through December 2026, never sell. Value at the last close.

python charts/szenario/2026-12-16-monthly_500_since_2000.py [video|preview|still]
"""
import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
import pandas as pd
from data import yahoo, fred

MONTHLY = 500.0
START = "2000-01-01"

px = yahoo("spy")["AdjClose"].loc[START:].dropna()
last_day = px.index[-1]

# First trading day of each month = purchase days
buy_days = px.groupby(px.index.to_period("M")).apply(lambda s: s.index[0])
buy_days = pd.DatetimeIndex(buy_days.values)
shares_bought = pd.Series(MONTHLY / px.loc[buy_days].values, index=buy_days)

# Daily account value and cumulative contributions
shares = shares_bought.reindex(px.index).fillna(0).cumsum()
value = shares * px
paid = pd.Series(MONTHLY, index=buy_days).reindex(px.index).fillna(0).cumsum()

n_buys = len(buy_days)
end_value = value.iloc[-1]
end_paid = paid.iloc[-1]

# Largest drop of the account value from a previous high (includes new money)
peak = value.cummax()
dd = value / peak - 1
trough_day = dd.idxmin()
peak_day = value.loc[:trough_day].idxmax()

# Index (SPY total return) drop over the same stretch, for reference
spy_peak = px.loc[:trough_day].loc["2007-01-01":].idxmax()
spy_trough = px.loc[spy_peak:"2009-12-31"].idxmin()
spy_dd = px.loc[spy_trough] / px.loc[spy_peak] - 1

# Periods when the account was worth less than what had been paid in (month-end view)
me = pd.DataFrame({"value": value, "paid": paid}).resample("ME").last()
under = me[me["value"] < me["paid"]]
last_under = under.index[-1] if len(under) else None
under_2009 = me.loc["2009-03"]

# Same on month-end values (as drawn in the video)
me_dd = me["value"] / me["value"].cummax() - 1
me_trough = me_dd.idxmin()
me_peak = me["value"].loc[:me_trough].idxmax()

# Daily view: last day below contributions; current drop from the account high
below_daily = value[value < paid]
last_under_daily = below_daily.index[-1]
acct_high_day = value.idxmax()
cur_dd = end_value / value.max() - 1

# Value at the March 2009 low (daily) and paid in by then
v_low = value.loc[trough_day]
p_low = paid.loc[trough_day]

# Inflation: CPI, latest month available, contributions in today's dollars
cpi = fred("CPIAUCSL")
cpi_last = cpi.index[-1]
cpi_m = cpi.reindex(buy_days.to_period("M").to_timestamp(), method="ffill")
paid_today_dollars = (MONTHLY * cpi.iloc[-1] / cpi_m.values).sum()

# Money-weighted annual return (IRR) on the monthly contributions
flows = [(d, -MONTHLY) for d in buy_days] + [(last_day, end_value)]
def npv(r):
    t0 = flows[0][0]
    return sum(cf / (1 + r) ** ((d - t0).days / 365.25) for d, cf in flows)
lo, hi = -0.5, 1.0
for _ in range(200):
    mid = (lo + hi) / 2
    if npv(mid) > 0:
        lo = mid
    else:
        hi = mid
irr = mid

# Lump-sum check for context: SPY total return from first buy to last close
lump_cagr = (px.iloc[-1] / px.loc[buy_days[0]]) ** (365.25 / (last_day - buy_days[0]).days) - 1

if __name__ == "__main__":
    print(f"Data: SPY AdjClose {px.index[0]:%Y-%m-%d} to {last_day:%Y-%m-%d}")
    print(f"Purchases: {n_buys} x ${MONTHLY:,.0f}, {buy_days[0]:%Y-%m-%d} to {buy_days[-1]:%Y-%m-%d}")
    print(f"Paid in: ${end_paid:,.0f}")
    print(f"Account value {last_day:%Y-%m-%d}: ${end_value:,.0f}  ({end_value/end_paid:.2f}x paid in)")
    print(f"Money-weighted return (IRR): {irr*100:.2f}% a year")
    print(f"Largest account drop: {dd.min()*100:.1f}% from {peak_day:%Y-%m-%d} (${value.loc[peak_day]:,.0f}) "
          f"to {trough_day:%Y-%m-%d} (${v_low:,.0f}); paid in by then ${p_low:,.0f}")
    print(f"Largest month-end drop: {me_dd.min()*100:.1f}% from {me_peak:%Y-%m} (${me.loc[me_peak,'value']:,.0f}) "
          f"to {me_trough:%Y-%m} (${me.loc[me_trough,'value']:,.0f}); paid in ${me.loc[me_trough,'paid']:,.0f}")
    print(f"SPY total-return drop {spy_peak:%Y-%m-%d} to {spy_trough:%Y-%m-%d}: {spy_dd*100:.1f}%")
    print(f"Month-ends with value below paid in: {len(under)}; last: {last_under:%Y-%m}")
    print(f"  month-ends from Jan 2000 through {last_under:%b %Y}: {len(me.loc[:last_under])}")
    print("  months under water:", ", ".join(f"{d:%Y-%m}" for d in under.index))
    print(f"Last trading day below paid in (daily): {last_under_daily:%Y-%m-%d}")
    print(f"Account high: {acct_high_day:%Y-%m-%d} ${value.max():,.0f}; at end {cur_dd*100:.1f}% below it")
    print(f"Month-end Mar 2009: value ${under_2009['value'].iloc[0]:,.0f}, paid ${under_2009['paid'].iloc[0]:,.0f}")
    print(f"Contributions in today's dollars (CPI {cpi_last:%b %Y}): ${paid_today_dollars:,.0f}")
    print(f"Lump-sum SPY total return Jan 2000 to end, for context: {lump_cagr*100:.2f}% a year")
    top = shares_bought.sort_values(ascending=False).head(5)
    print("Purchases with the most shares per $500:", ", ".join(f"{d:%Y-%m}" for d in top.index))
    print(f"SPY total-return high in 2000: {px.loc['2000'].idxmax():%Y-%m-%d}, "
          f"{(px.loc['2000'].max()/px.iloc[0]-1)*100:.1f}% above the Jan 3, 2000 close")
    for y in [2002, 2007, 2009, 2012, 2020, 2022, 2025]:
        r = me.loc[str(y)].iloc[-1]
        print(f"  end {y}: value ${r['value']:,.0f}, paid ${r['paid']:,.0f}")

    # ---- Video (4x5) and still of the end state ----
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode in ("video", "preview", "still"):
        from video import line_video, usd
        val_m = value.resample("ME").last()
        val_m.index = val_m.index.where(val_m.index <= last_day, last_day)
        paid_m = paid.resample("ME").last()
        paid_m.index = val_m.index
        out_dir = os.path.join(ROOT, "posts", "2026-12")
        out = os.path.join(out_dir, "2026-12-16-monthly_500_since_2000_4x5.mp4")
        kw = dict(
            fmt="4x5", log=True,
            title=["$500 a month, starting", "near the 2000 peak"],
            subtitle="S&P 500 ETF (SPY), dividends reinvested, log scale",
            source=f"Source: Yahoo Finance, SPY, Jan 2000 to {last_day:%b} {last_day.day}, {last_day:%Y}. Before taxes and costs.",
            main_label=f"{usd(end_value)}\naccount\nvalue",
            second=paid_m, second_label=f"{usd(end_paid)}\npaid in",
            caption="Below the amount paid in for long stretches.",
            yticks=[1e3, 1e4, 1e5, 1e6], ylim=(300, 3e6), year_step=5,
        )
        if mode == "preview":
            print(line_video(val_m, out, preview=[0.5, 5.0, 9.5, 12.0, 15.5], **kw))
        elif mode == "still":
            import shutil
            p = line_video(val_m, out, preview=[15.9], **kw)[0]
            dst = os.path.join(out_dir, "2026-12-16-monthly_500_since_2000.png")
            shutil.move(p, dst)
            print(dst)
        else:
            print(line_video(val_m, out, **kw))
