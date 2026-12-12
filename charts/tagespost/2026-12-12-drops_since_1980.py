"""Tagespost 2026-12-12: S&P 500 declines from a record close since 1980.

python charts/tagespost/2026-12-12-drops_since_1980.py [preview|stats]

Drawdown = close / highest close so far - 1 (price index ^GSPC, Yahoo Finance,
running maximum computed from the first observation in 1970). An episode starts
at a record close and ends at the next record close. Counted are episodes whose
starting record falls on or after 1980-01-01 and whose decline reached 10% or more.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import pandas as pd
from data import yahoo
from video import line_video

c = yahoo("spx")["Close"].dropna()
rm = c.cummax()
dd = (c / rm - 1) * 100

# Episodes from record to next record
eps, cur, peak_d, peak_v = [], None, None, None
for t, v in c.items():
    if v >= rm[t]:
        if cur is not None:
            cur["recovered"] = t
            eps.append(cur)
            cur = None
        peak_d, peak_v = t, v
    else:
        if cur is None:
            cur = {"peak": peak_d, "peak_close": peak_v, "low": 0.0, "trough": None, "recovered": None}
        x = (v / peak_v - 1) * 100
        if x < cur["low"]:
            cur["low"], cur["trough"] = x, t
if cur is not None:
    eps.append(cur)
E = pd.DataFrame(eps)
E = E[(E.peak >= "1980-01-01") & (E.low <= -10)]
done = E[E.recovered.notna()]
end = c.index[-1]

if "stats" in sys.argv or "preview" not in sys.argv:
    pd.set_option("display.width", 200)
    print(E.assign(low=E.low.round(1)).to_string())
    print(f"Completed declines of 10%+ since 1980: {len(done)}, all recovered: {done.recovered.notna().all()}")
    print(f"... of which 20%+: {(done.low <= -20).sum()}")
    print(f"Latest close {end:%Y-%m-%d}: {c.iloc[-1]:.2f}, record {rm.iloc[-1]:.2f} on {c.idxmax():%Y-%m-%d}, "
          f"decline {dd.iloc[-1]:.2f}%")
    yrs = (done.recovered - done.peak).dt.days / 365.25
    print("Years from record to new record:", yrs.round(1).tolist())
    if "stats" in sys.argv:
        sys.exit()

main = dd.loc["1980-01-01":]
preview = [0.5, 5.0, 9.5, 12.5] if "preview" in sys.argv else None
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "posts", "2026-12",
                   "2026-12-12-drops_since_1980_4x5.mp4")
print(line_video(
    main, out, fmt="4x5",
    title=[f"{len(done)} earlier drops of 10%+", "since 1980, all recovered"],
    subtitle="S&P 500, decline from its record close, %",
    source=f"Source: Yahoo Finance (^GSPC), daily, Jan 1980 to {end:%b %-d, %Y}. Price index, no dividends.",
    main_label=f"{dd.iloc[-1]:.1f}%\n{end:%b %-d}",
    caption="Each earlier drop ended at a new record.",
    value_format=lambda v: f"{v:.1f}%",
    yticks=[0, -10, -20, -30, -40, -50], ylim=(-60, 3), year_step=10,
    preview=preview,
))
