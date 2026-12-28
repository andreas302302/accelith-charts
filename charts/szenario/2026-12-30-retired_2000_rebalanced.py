"""Scenario post 2026-12-30: you retired in January 2000 with $1 million and
withdrew $40,000 a year, raised with inflation. All stocks versus 60% stocks
and 40% Treasury bonds, rebalanced every January.

Data: Aswath Damodaran, NYU Stern, annual returns 1928-2025 (histretSP.xls,
sheet "Returns by year"): S&P 500 including dividends, US Treasury bond
(10-year) total return. Inflation: US consumer price index (CPI-U, all items,
seasonally adjusted), U.S. Bureau of Labor Statistics, December values.

Rules:
- Start: $1,000,000 on January 1, 2000.
- Withdrawal at the start of every year 2000-2025: $40,000 in the first year,
  then raised each year by CPI inflation (December to December).
- Portfolio A: 100% S&P 500. Portfolio B: 60% S&P 500, 40% 10-year Treasury
  bonds, reset to 60/40 every January after the withdrawal.
- Values at the end of each year, end value December 31, 2025.
- Before taxes and costs (no fund fees, trading costs or taxes).

python charts/szenario/2026-12-30-retired_2000_rebalanced.py [video|preview|still]
"""
import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
import pandas as pd
from data import fred, damodaran_path

START_VALUE = 1_000_000.0
FIRST_WITHDRAWAL = 40_000.0
Y0, Y1 = 2000, 2025

# --- Data ---------------------------------------------------------------
raw = pd.read_excel(damodaran_path("histretSP.xls"), "Returns by year", header=None)
hdr = raw.index[raw.iloc[:, 0].astype(str).str.strip() == "Year"][0]
assert "S&P 500" in str(raw.iloc[hdr, 1]) and "T. Bond" in str(raw.iloc[hdr, 4])
ret = raw.iloc[hdr + 1:, [0, 1, 4]]
ret.columns = ["year", "stocks", "bonds"]
ret = ret[pd.to_numeric(ret["year"], errors="coerce").notna()]
ret["year"] = ret["year"].astype(int)
ret = ret.set_index("year").astype(float).loc[1928:]

cpi = fred("CPIAUCSL")
dec = cpi[cpi.index.month == 12]
dec.index = dec.index.year


def run(w_stocks, withdraw_at_start=True):
    v = START_VALUE
    path, wd = {Y0 - 1: v}, {}
    for y in range(Y0, Y1 + 1):
        # start of year: CPI of the prior December; end of year: CPI of that December
        w = FIRST_WITHDRAWAL * dec.loc[y - 1 if withdraw_at_start else y] / dec.loc[Y0 - 1]
        wd[y] = w
        if withdraw_at_start:
            v -= w
        growth = w_stocks * (1 + ret.loc[y, "stocks"]) + (1 - w_stocks) * (1 + ret.loc[y, "bonds"])
        v *= growth
        if not withdraw_at_start:
            v -= w
        assert v > 0, f"depleted in {y}"
        path[y] = v
    return pd.Series(path), pd.Series(wd)


A, wd = run(1.0)
B, _ = run(0.6)
A_end_alt, _ = run(1.0, withdraw_at_start=False)
B_end_alt, _ = run(0.6, withdraw_at_start=False)

total_wd = wd.sum()
deflator = dec.loc[Y0 - 1] / dec.loc[Y1]          # to December 1999 dollars (Dec 1999 CPI)
cum_stocks = (1 + ret.loc[Y0:Y1, "stocks"]).prod()
cum_bonds = (1 + ret.loc[Y0:Y1, "bonds"]).prod()
cagr = lambda c: c ** (1 / (Y1 - Y0 + 1)) - 1
cum_6040 = (0.6 * (1 + ret.loc[Y0:Y1, "stocks"]) + 0.4 * (1 + ret.loc[Y0:Y1, "bonds"])).prod()
cum_infl = dec.loc[Y1] / dec.loc[Y0 - 1]


def run_from(start, w_stocks, years=Y1 - Y0 + 1):
    """Same rules for another start year (CPI data start in 1947); None if depleted."""
    v = START_VALUE
    for y in range(start, start + years):
        v -= FIRST_WITHDRAWAL * dec.loc[y - 1] / dec.loc[start - 1]
        if v <= 0:
            return None
        v *= w_stocks * (1 + ret.loc[y, "stocks"]) + (1 - w_stocks) * (1 + ret.loc[y, "bonds"])
    return v


def low(s):
    return s.idxmin(), s.min()


def max_drop(s):
    dd = s / s.cummax() - 1
    t = dd.idxmin()
    p = s.loc[:t].idxmax()
    return p, t, dd.min()


if __name__ == "__main__":
    print(f"Data: Damodaran annual returns {ret.index[0]}-{ret.index[-1]}; CPI Dec {Y0-1} {dec.loc[Y0-1]:.3f}, Dec {Y1} {dec.loc[Y1]:.3f}")
    print(f"Period: Jan 1, {Y0} to Dec 31, {Y1} ({Y1-Y0+1} years)")
    print(f"S&P 500 incl. dividends, {Y0}-{Y1}: x{cum_stocks:.2f}, {cagr(cum_stocks)*100:.2f}% a year")
    print(f"10y Treasury bond, {Y0}-{Y1}: x{cum_bonds:.2f}, {cagr(cum_bonds)*100:.2f}% a year")
    print(f"60/40 rebalanced, no withdrawals, {Y0}-{Y1}: x{cum_6040:.2f}, {cagr(cum_6040)*100:.2f}% a year")
    print(f"Inflation Dec {Y0-1} to Dec {Y1}: x{cum_infl:.3f} ({(cum_infl-1)*100:.1f}%)")
    print(f"Withdrawals: {len(wd)}, first ${wd.iloc[0]:,.0f} ({Y0}), last ${wd.iloc[-1]:,.0f} ({Y1}), total ${total_wd:,.0f}")
    for name, s in (("A 100% stocks", A), ("B 60/40 rebalanced", B)):
        p, t, d = max_drop(s)
        ly, lv = low(s)
        print(f"{name}: end {Y1} ${s.iloc[-1]:,.0f} (in Dec {Y0-1} dollars ${s.iloc[-1]*deflator:,.0f}); "
              f"lowest year-end {ly} ${lv:,.0f}; largest year-end drop {d*100:.1f}% ({p} to {t})")
    print(f"A below $500,000 first at end of: {A[A < 5e5].index[0]}; end 2002: ${A.loc[2002]:,.0f}; end 2008: ${A.loc[2008]:,.0f}")
    print(f"B end 2002: ${B.loc[2002]:,.0f}; end 2008: ${B.loc[2008]:,.0f}; end 2021: ${B.loc[2021]:,.0f}; end 2022: ${B.loc[2022]:,.0f} "
          f"({(B.loc[2022]/B.loc[2021]-1)*100:.1f}%)")
    print(f"B back above $1,000,000 first at end of: {B[(B.index > Y0) & (B >= 1e6)].index[0]}")
    print(f"Years with a loss, A: {[y for y in range(Y0, Y1+1) if A[y] < A[y-1]]}")
    print(f"Years with a loss, B: {[y for y in range(Y0, Y1+1) if B[y] < B[y-1]]}")
    print(f"Ratio B/A at end: {B.iloc[-1]/A.iloc[-1]:.1f}x")
    starts = range(dec.index.min() + 1, Y1 - (Y1 - Y0) + 1)
    comp = {y0: (run_from(y0, 1.0), run_from(y0, 0.6)) for y0 in starts}
    a_vals = {y0: (a or 0.0) for y0, (a, b) in comp.items()}
    rank = sorted(a_vals, key=a_vals.get).index(Y0) + 1
    a_more = [y0 for y0, (a, b) in comp.items() if (a or 0) > (b or 0)]
    print(f"Same rules over {Y1-Y0+1} years, start years {starts[0]}-{starts[-1]} ({len(starts)}): "
          f"all-stock end value for {Y0} ranks {rank} of {len(starts)} from the bottom; "
          f"depleted all-stock: {[y0 for y0,(a,b) in comp.items() if a is None]}; depleted 60/40: {[y0 for y0,(a,b) in comp.items() if b is None]}")
    print(f"Start years where all stocks ended above 60/40: {len(a_more)} of {len(starts)}")
    worst5 = sorted(a_vals, key=a_vals.get)[:5]
    print("Lowest all-stock end values by start year: " + ", ".join(f"{y0} ${a_vals[y0]:,.0f}" for y0 in worst5))
    gs10 = fred("GS10")
    print(f"10-year Treasury yield (Federal Reserve H.15, monthly): Dec {Y0-1} {gs10.loc[f'{Y0-1}-12'].iloc[0]:.2f}%, "
          f"Dec {Y1} {gs10.loc[f'{Y1}-12'].iloc[0]:.2f}%, low {gs10.loc[f'{Y0}':f'{Y1}'].min():.2f}% "
          f"({gs10.loc[f'{Y0}':f'{Y1}'].idxmin():%b %Y})")
    print("Bond and stock returns in the stock losing years: " + ", ".join(
        f"{y} bonds {ret.loc[y,'bonds']*100:+.1f}% / stocks {ret.loc[y,'stocks']*100:+.1f}%" for y in (2000, 2001, 2002, 2008)))
    print(f"Bond return {2022}: {ret.loc[2022,'bonds']*100:.1f}%, stocks {2022}: {ret.loc[2022,'stocks']*100:.1f}%")
    print(f"Sensitivity, withdrawals at year end (raised with that year's inflation): A ${A_end_alt.iloc[-1]:,.0f}, B ${B_end_alt.iloc[-1]:,.0f}")
    print("Year-end values:")
    for y in A.index:
        print(f"  {y}: A ${A[y]:>12,.0f}  B ${B[y]:>12,.0f}  withdrawal {('$%9.0f' % wd[y]) if y in wd else '':>10}")

    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode in ("video", "preview", "still"):
        from video import line_video, usd
        idx = pd.to_datetime([f"{y}-12-31" for y in B.index])
        a = pd.Series(A.values, index=idx)   # main line: all stocks
        b = pd.Series(B.values, index=idx)   # comparison: 60/40
        out_dir = os.path.join(ROOT, "posts", "2026-12")
        out = os.path.join(out_dir, "2026-12-30-retired_2000_rebalanced_4x5.mp4")
        kw = dict(
            fmt="4x5", log=False,
            title=["Retired in 2000 with $1M:", "two mixes, two endings"],
            subtitle="Nominal year-end value, 2000 to 2025, after $40,000 a year plus inflation",
            source="Source: Damodaran (NYU Stern) to 2025, S&P 500 with dividends, "
                   "10y Treasury; BLS CPI. Before taxes and costs.",
            main_label=f"${A.iloc[-1]/1e3:.0f}K\nall stocks",
            second=b, second_label=f"${B.iloc[-1]/1e6:.2f}M\n60/40,\nrebalanced",
            caption="From most start years since 1948, stocks ended ahead.",
            yticks=[500e3, 1e6, 1.5e6], ylim=(0, 1.5e6), year_step=5,
        )
        if mode == "preview":
            print(line_video(a, out, preview=[0.5, 5.0, 9.5, 12.0, 15.5], **kw))
        elif mode == "still":
            import shutil
            p = line_video(a, out, preview=[15.9], **kw)[0]
            dst = os.path.join(out_dir, "2026-12-30-retired_2000_rebalanced.png")
            shutil.move(p, dst)
            print(dst)
        else:
            print(line_video(a, out, **kw))
