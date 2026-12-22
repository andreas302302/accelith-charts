"""Public data sources reachable from cloud runs (GitHub raw).

Most sources are mirrored daily into data/ by the GitHub Action "Data sync"
(fetch_data.py). data/catalog.json lists every dataset with title, source page
and last observation. Inside a clone of this repository the local files are
read; otherwise the raw GitHub copy.
"""
import io, json, os, urllib.request
import pandas as pd

SHILLER_URL = "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"
RAW = "https://raw.githubusercontent.com/andreas302302/accelith-charts/main/"
_DIR = os.path.dirname(os.path.abspath(__file__))


def _read(rel):
    """Bytes of a repository file, local clone first, then GitHub raw."""
    path = os.path.join(_DIR, rel)
    if os.path.exists(path):
        with open(path, "rb") as f:
            return f.read()
    with urllib.request.urlopen(RAW + rel, timeout=60) as r:
        return r.read()


def shiller():
    """Robert Shiller S&P 500 monthly data (price, dividend, earnings, CPI), mirror on GitHub."""
    try:
        raw = _read("data/shiller/data.csv").decode()
    except Exception:
        with urllib.request.urlopen(SHILLER_URL, timeout=60) as r:
            raw = r.read().decode()
    return pd.read_csv(io.StringIO(raw), parse_dates=["Date"]).set_index("Date")


def catalog():
    """Dict of all mirrored datasets (see data/catalog.json)."""
    return json.loads(_read("data/catalog.json"))["datasets"]


def fred(series_id):
    """Interest rate or CPI series (Federal Reserve H.15, BLS; named by FRED ID) as float Series indexed by date (missing values dropped)."""
    df = pd.read_csv(io.BytesIO(_read(f"data/fred/{series_id}.csv")))
    df.columns = ["date", "value"]
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna()
    df.index = pd.to_datetime(df["date"])
    return df["value"].rename(series_id)


def yahoo(name):
    """Daily prices from Yahoo Finance: yahoo("spy"), yahoo("rsp"), yahoo("spx").
    Column AdjClose includes reinvested dividends (total return)."""
    df = pd.read_csv(io.BytesIO(_read(f"data/yahoo/{name}.csv")), parse_dates=["Date"])
    return df.set_index("Date")


def french(stem, annual=False):
    """Kenneth French factor file as DataFrame in percent.

    Monthly table by default (index YYYY-MM), annual table with annual=True (index year).
    Only the first table block of the file is read (value-weighted factors).
    """
    lines = _read(f"data/french/{stem}.csv").decode("latin-1").splitlines()
    blocks, cur = [], None
    for ln in lines:
        parts = [p.strip() for p in ln.split(",")]
        if parts and parts[0] == "" and len(parts) > 1 and any(parts[1:]):
            cur = {"cols": [p for p in parts[1:] if p], "rows": []}
            blocks.append(cur)
        elif cur is not None and parts and parts[0].isdigit():
            cur["rows"].append(parts)
        elif cur is not None and cur["rows"]:
            cur = None
    want = [b for b in blocks if b["rows"] and len(b["rows"][0][0]) == (4 if annual else 6)][0]
    df = pd.DataFrame([r[1:len(want["cols"]) + 1] for r in want["rows"]], columns=want["cols"],
                      index=[r[0] for r in want["rows"]]).astype(float)
    if not annual:
        df.index = pd.to_datetime(df.index, format="%Y%m")
    else:
        df.index = df.index.astype(int)
    return df


def damodaran_path(name):
    """Local path of a Damodaran xls (e.g. "histretSP.xls"); read with pandas + xlrd."""
    return os.path.join(_DIR, "data", "damodaran", name)
