"""Scenario post 2026-12-23: $5,000 a year into an S&P 500 fund, always on the
most expensive day of the year, compared with the first trading day of the year.

Data: SPDR S&P 500 ETF (SPY), daily AdjClose from Yahoo Finance (dividends
reinvested, fund fee included, before taxes and trading costs); CPI from FRED.
Rule: one purchase of $5,000 per calendar year, 1994 (first full year of SPY)
through 2026, never sell. "Most expensive day" = highest dividend-adjusted close
of the calendar year, known only in hindsight. 2026 counts through the last close.
Value at the last close.

python charts/szenario/2026-12-23-worst_day_every_year.py [chart]
Writes posts/2026-12/2026-12-23-worst_day_every_year.png (16:9) and ..._4x5.png.
"""
import os, sys, textwrap
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
import pandas as pd
from data import yahoo, fred

AMOUNT = 5000.0
START = "1994-01-01"
END = "2026-12-18"   # fixed so that the published numbers stay reproducible

spy = yahoo("spy").loc[START:END]
px = spy["AdjClose"].dropna()
last = px.index[-1]
by_year = px.groupby(px.index.year)
days = {
    "worst": pd.DatetimeIndex(by_year.idxmax().values),
    "first": pd.DatetimeIndex(by_year.apply(lambda s: s.index[0]).values),
    "best": pd.DatetimeIndex(by_year.idxmin().values),
}
n = len(days["worst"])


def account(d):
    """Daily account value and cumulative contributions for purchase days d."""
    bought = pd.Series(AMOUNT / px.loc[d].values, index=d)
    value = bought.reindex(px.index).fillna(0).cumsum() * px
    paid = pd.Series(AMOUNT, index=d).reindex(px.index).fillna(0).cumsum()
    return value.loc[d[0]:], paid.loc[d[0]:]


def irr(d, end_value):
    lo, hi = -0.5, 1.0
    for _ in range(200):
        r = (lo + hi) / 2
        npv = end_value / (1 + r) ** ((last - d[0]).days / 365.25) - sum(
            AMOUNT / (1 + r) ** ((x - d[0]).days / 365.25) for x in d)
        lo, hi = (r, hi) if npv > 0 else (lo, r)
    return r


res = {k: account(d) for k, d in days.items()}
end = {k: v[0].iloc[-1] for k, v in res.items()}
total = AMOUNT * n

print(f"Data: SPY AdjClose {px.index[0]:%Y-%m-%d} to {last:%Y-%m-%d}")
print(f"Purchases: {n} x ${AMOUNT:,.0f} = ${total:,.0f}")
for k in days:
    v, p = res[k]
    dd = v / v.cummax() - 1
    t = dd.idxmin(); pk = v.loc[:t].idxmax()
    below = v[v < p]
    print(f"[{k}] end ${end[k]:,.0f} ({end[k]/total:.2f}x), IRR {irr(days[k], end[k])*100:.2f}% a year")
    print(f"    largest drop {dd.min()*100:.1f}%: {pk:%Y-%m-%d} ${v[pk]:,.0f} -> {t:%Y-%m-%d} ${v[t]:,.0f} (paid in ${p[t]:,.0f})")
    print(f"    last close below paid in: {below.index[-1]:%Y-%m-%d}; high {v.idxmax():%Y-%m-%d} ${v.max():,.0f}, now {dd.iloc[-1]*100:.1f}%")
gap = end["first"] - end["worst"]
print(f"First day minus worst day: ${gap:,.0f}; worst = {end['worst']/end['first']*100:.1f}% of first (-{(1-end['worst']/end['first'])*100:.1f}%)")
v, p = res["worst"]
for y in (1999, 2002, 2008, 2012, 2019, 2022, 2025):
    print(f"    end {y}, worst day: value ${v.loc[str(y)].iloc[-1]:,.0f}, paid ${p.loc[str(y)].iloc[-1]:,.0f}")
me = pd.DataFrame({"v": v, "p": p}).resample("ME").last()
print(f"Month-ends below paid in: {(me.v < me.p).sum()} of {len(me)}; "
      f"from {me[me.v < me.p].index[0]:%Y-%m} to {me[me.v < me.p].index[-1]:%Y-%m}")
print("Months below:", ", ".join(f"{d:%Y-%m}" for d in me[me.v < me.p].index))
w = days["worst"]
print("Worst days:", ", ".join(f"{d:%Y-%m-%d}" for d in w))
print(f"Worst day in December: {(w.month == 12).sum()} of {n}; average wait after the first trading day: "
      f"{sum((a - b).days for a, b in zip(w, days['first']))/n:.0f} days")
drop = pd.Series({d.year: px.loc[d:].min() / px.loc[d] - 1 for d in w})
print("Deepest later close below purchase price (%), adjusted:", (drop * 100).round(1).to_dict())
raw_days = pd.DatetimeIndex(spy["Close"].groupby(spy.index.year).idxmax().values)
print(f"Check, worst day by unadjusted close: end ${account(raw_days)[0].iloc[-1]:,.0f}")
cpi = fred("CPIAUCSL")
real = sum(AMOUNT * cpi.iloc[-1] / cpi.loc[:d].iloc[-1] for d in w)
print(f"Contributions in {cpi.index[-1]:%b %Y} dollars: ${real:,.0f}")

if len(sys.argv) > 1 and sys.argv[1] == "chart":
    import matplotlib.pyplot as plt
    from accelith_style import canvas, label_end, GOLD, MUTED, NAVY, STEEL, SERIF
    m = {k: res[k][0].resample("ME").last() for k in ("worst", "first")}
    for s in m.values():
        s.index = s.index.where(s.index <= last, last)
    TITLE = r"Bad timing every year still turned \$165K into \$1.16M"  # checked against the result below
    assert round(total) == 165000 and f"{end['worst']/1e6:.2f}" == "1.16"
    NB = "\u00a0"
    SUB = (r"Account value in US dollars, \$5,000 a year into an S&P" + NB + "500 fund (SPY), "
           "dividends reinvested, 1994 to 2026")
    SRC = (f"Source: Yahoo Finance, SPY adjusted close, data through {last:%b} {last.day}, {last.year}. "
           "Worst day: highest adjusted close of each calendar year. Before taxes and costs.")
    out = os.path.join(ROOT, "posts", "2026-12", "2026-12-23-worst_day_every_year")

    def draw(ax, sep):
        ax.plot(m["first"].index, m["first"], color=MUTED, lw=2.5)
        ax.plot(m["worst"].index, m["worst"], color=GOLD, lw=3)
        lab = lambda v: f"\\${v/1e6:.2f}M"
        label_end(ax, m["first"], MUTED, f"{lab(end['first'])}\nfirst trading\nday" + sep)
        label_end(ax, m["worst"], GOLD, sep + f"{lab(end['worst'])}\nworst day\nof the year")
        for c in ax.collections:
            c.set_clip_on(False)
        dd = res["worst"][0] / res["worst"][0].cummax() - 1
        low = m["worst"].index[m["worst"].index.get_loc(dd.idxmin().to_period("M").to_timestamp("M").normalize())]
        ax.annotate(f"Oct 2007 to Mar 2009:\nworst-day account fell {abs(dd.min())*100:.0f}%", (low, m["first"][low]),
                    xytext=(low, 3.2e5), ha="right", va="bottom", color="#FFFFFF", fontsize=14,
                    arrowprops=dict(arrowstyle="-", relpos=(1, 0), color=STEEL, lw=1.2))
        ax.set_xlim(pd.Timestamp("1994-01-01"), last)
        ax.set_ylim(0, 1.5e6)
        ax.set_yticks([0, 5e5, 1e6, 1.5e6])
        ax.set_yticklabels([r"\$0", r"\$500K", r"\$1M", r"\$1.5M"])

    fig, ax = canvas(TITLE, SUB, SRC)
    fig.texts[-1].set_color(MUTED)
    draw(ax, "\n")
    fig.savefig(out + ".png", facecolor=NAVY)

    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY); ax.set_facecolor(NAVY)
    fig.text(0.08, 0.955, "A C C E L I T H", fontsize=15, color=MUTED, family=SERIF)
    fig.text(0.08, 0.925, "\n".join(textwrap.wrap(TITLE, 30)), fontsize=36, color="#FFFFFF",
             family=SERIF, va="top", linespacing=1.15)
    fig.text(0.08, 0.80, "\n".join(textwrap.wrap(SUB, 58)), fontsize=17, color=MUTED, va="top")
    fig.text(0.08, 0.03, "\n".join(textwrap.wrap(SRC, 95)), fontsize=12, color=MUTED)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=15, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)
    plt.subplots_adjust(left=0.13, right=0.78, top=0.70, bottom=0.11)
    draw(ax, "\n")
    fig.savefig(out + "_4x5.png", facecolor=NAVY)
