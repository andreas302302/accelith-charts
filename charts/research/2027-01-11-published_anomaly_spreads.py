"""Research post 2027-01-11 (Quant): Publication Shrinks a Factor Premium and Trading Costs Claim Much of the Rest.

Bar chart: increase in quoted spreads for a one-standard-deviation increase in long
exposure, for published and yet-to-be-published anomalies.
Data: Cooper and Kim (2026), "Anomaly Exposure and Market Quality", SSRN 7260098, Table 4,
column 1 (LongExpAfter 0.2451, LongExpBefore 0.0264). Checked against the original paper.

Usage: python charts/research/2027-01-11-published_anomaly_spreads.py [4x5]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _two_bars import two_bars  # noqa: E402

two_bars(
    title="Published anomalies point to wider spreads",
    sub="Increase in quoted spreads per standard deviation of long exposure, in %",
    src=("Source: Cooper and Kim (2026), Anomaly Exposure and Market Quality, working paper, Table 4. "
         "US stocks, 1993 to 2025. Statistical association."),
    labels=["Published anomalies", "Anomalies not yet\npublished at the time"],
    values=[24.5, 2.6],
    fmt="{:.1f}%", ylim=28, name="2027-01-11-published_anomaly_spreads",
    four_five=len(sys.argv) > 1 and sys.argv[1] == "4x5",
)
