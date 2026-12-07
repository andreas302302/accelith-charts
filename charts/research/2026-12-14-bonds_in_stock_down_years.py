"""Research post 2026-12-14 (Quant): Defensive Assets Are a Bet on the Next Shock.

Bar chart: in every calendar year with a negative S&P 500 total return since 1928,
the return of the S&P 500 and of 10-year US Treasuries side by side.
Data: Damodaran, histretSP.xls, sheet "Returns by year" (nominal, before taxes and costs).
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from accelith_style import GOLD, MUTED, STEEL, WHITE, canvas, save  # noqa: E402
from data import damodaran_path  # noqa: E402

raw = pd.read_excel(damodaran_path("histretSP.xls"), "Returns by year", header=None)
t = raw.iloc[20:, [0, 1, 4]]
t.columns = ["year", "stocks", "bonds"]
t = t[pd.to_numeric(t["year"], errors="coerce").between(1900, 2100)].astype(float)
t["year"] = t["year"].astype(int)
first, last = t["year"].min(), t["year"].max()
down = t[t["stocks"] < 0].reset_index(drop=True)
both = down[down["bonds"] < 0]

print(f"Data {first} to {last}: {len(down)} years with negative stock returns")
print(f"Bonds also negative in {len(both)} of them: {list(both['year'])}")
print(down.assign(stocks=lambda d: (d.stocks * 100).round(1),
                  bonds=lambda d: (d.bonds * 100).round(1)).to_string(index=False))

fig, ax = canvas(
    "When stocks fell, Treasuries usually held up. Not in 2022.",
    f"Annual return in every year the S&P 500 lost money, {first} to {last}, in %",
    f"Source: Damodaran Online, Historical Returns on Stocks, Bonds and Bills (data through {last}). "
    "S&P 500 with dividends, 10-year US Treasury total return, nominal. Before taxes and costs.",
)
x = np.arange(len(down))
w = 0.4
ax.bar(x - w / 2, down["stocks"] * 100, w, color=MUTED, label="S&P 500")
ax.bar(x + w / 2, down["bonds"] * 100, w, color=GOLD, label="10-year Treasuries")
ax.axhline(0, color=STEEL, lw=1)
ax.set_xticks(x)
ax.set_xticklabels([str(y) for y in down["year"]], rotation=90, fontsize=12)
ax.set_xlim(-0.8, len(down) - 0.2)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f}" if v else "0")

i = int(down.index[down["year"] == 2022][0])
r = down.loc[i]
ax.annotate(f"2022\nStocks {r.stocks * 100:.1f}%\nTreasuries {r.bonds * 100:.1f}%",
            (i, r.bonds * 100), xytext=(30, -10), textcoords="offset points",
            color=WHITE, fontsize=15, va="top", annotation_clip=False)
leg = ax.legend(loc="upper left", frameon=False, fontsize=15, ncol=2)
for txt in leg.get_texts():
    txt.set_color(WHITE)

save(fig, "2026-12-14-bonds_in_stock_down_years.png")
