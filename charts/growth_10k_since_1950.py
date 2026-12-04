"""What $10,000 in US stocks became since 1950, before and after inflation."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import pandas as pd
from matplotlib.ticker import FixedLocator
from accelith_style import canvas, label_end, save, GOLD, MUTED
from data import shiller

df = shiller()
d = df.loc["1950-01":].dropna(subset=["Dividend"])
p, div, cpi = d["SP500"], d["Dividend"], d["Consumer Price Index"]
nominal = 10000 * ((p + div / 12) / p.shift(1)).fillna(1).cumprod()
real = nominal * cpi.iloc[0] / cpi  # value in 1950 dollars (purchasing power of 1950)
years = (len(d) - 1) / 12
end = d.index[-1]

print(f"End {end:%b %Y}: nominal ${nominal.iloc[-1]:,.0f}, real ${real.iloc[-1]:,.0f}")
print(f"CAGR nominal {((nominal.iloc[-1]/1e4)**(1/years)-1)*100:.2f}%, real {((real.iloc[-1]/1e4)**(1/years)-1)*100:.2f}%")

fig, ax = canvas(
    "What $10,000 in US stocks became since 1950",
    "S&P 500 with dividends reinvested, nominal and in 1950 dollars (log scale)",
    f"Source: Robert Shiller, S&P 500 monthly data incl. dividends and CPI, Jan 1950 to {end:%b %Y}. Before taxes and costs.",
)
ax.set_yscale("log")
ax.plot(nominal.index, nominal, color=GOLD, lw=3)
ax.plot(real.index, real, color=MUTED, lw=2.5)
ticks = [1e4, 1e5, 1e6, 1e7, 1e8]
ax.yaxis.set_major_locator(FixedLocator(ticks))
ax.set_yticklabels(["$10K", "$100K", "$1M", "$10M", "$100M"])
ax.minorticks_off()
ax.set_xlim(pd.Timestamp("1950-01-01"), end)
ax.set_ylim(5e3, 2e8)
fmt = lambda v: f"${v/1e6:.1f}M" if v >= 1e6 else f"${v/1e3:.0f}K"
label_end(ax, nominal, GOLD, f"{fmt(nominal.iloc[-1])}\nin today's dollars")
label_end(ax, real, MUTED, f"{fmt(real.iloc[-1])}\nin 1950 dollars")
print(save(fig, "growth_10k_since_1950.png"))
