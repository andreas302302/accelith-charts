"""Public data sources reachable from cloud runs (GitHub raw)."""
import io, urllib.request
import pandas as pd

SHILLER_URL = "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"


def shiller():
    """Robert Shiller S&P 500 monthly data (price, dividend, earnings, CPI), mirror on GitHub."""
    with urllib.request.urlopen(SHILLER_URL, timeout=60) as r:
        raw = r.read().decode()
    return pd.read_csv(io.StringIO(raw), parse_dates=["Date"]).set_index("Date")
