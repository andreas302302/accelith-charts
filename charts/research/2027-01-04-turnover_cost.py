"""Research post 2027-01-04 (Quant): Publication Shrinks a Factor Premium and Trading Costs Claim Much of the Rest.

Bar chart: yearly trading cost at a round-trip cost of 0.20 percent, for a portfolio
fully replaced every month and one fully replaced once a year. Own arithmetic, illustrative.

Usage: python charts/research/2027-01-04-turnover_cost.py [4x5]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _two_bars import two_bars  # noqa: E402

COST = 0.20
two_bars(
    title="Turnover sets the price of a strategy",
    sub="Trading cost per year at a round-trip cost of 0.20%, in %",
    src="Illustrative calculation by Accelith. Assumes a complete round trip costs 0.20%. Before taxes and other costs.",
    labels=["Fully replaced\nevery month", "Fully replaced\nonce a year"],
    values=[12 * COST, COST],
    fmt="{:.1f}%", ylim=2.8, name="2027-01-04-turnover_cost",
    four_five=len(sys.argv) > 1 and sys.argv[1] == "4x5",
)
