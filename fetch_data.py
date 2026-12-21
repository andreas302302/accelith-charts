"""Download public data sources into data/ (runs daily as GitHub Action "Data sync").

Cloud tasks cannot reach FRED, Yahoo Finance, Kenneth French or Damodaran directly,
but they can read this repository. This script stores the original files
unchanged and writes data/catalog.json with title, source page and data status.

Run locally:  python fetch_data.py
A source that fails keeps its last stored file; the run reports the failure.
"""
import datetime as dt
import hashlib
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

import pandas as pd

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
CATALOG = os.path.join(DATA, "catalog.json")
UA = {"User-Agent": "Mozilla/5.0 (accelith-charts data sync; github.com/andreas302302/accelith-charts)"}

# FRED series: (id, title, unit)
FRED = [
    ("DGS10", "10-Year Treasury yield", "percent"),
    ("DFII10", "10-Year TIPS real yield", "percent"),
    ("T10Y2Y", "10-Year minus 2-Year Treasury spread", "percentage points"),
    ("T10Y3M", "10-Year minus 3-Month Treasury spread", "percentage points"),
    ("FEDFUNDS", "Effective federal funds rate", "percent"),
    ("BAMLH0A0HYM2", "ICE BofA US High Yield option-adjusted spread", "percentage points"),
    ("BAMLC0A0CM", "ICE BofA US Corporate (investment grade) option-adjusted spread", "percentage points"),
    ("VIXCLS", "CBOE Volatility Index (VIX)", "index"),
    ("CPIAUCSL", "US Consumer Price Index, all items", "index 1982-84=100"),
    ("T10YIE", "10-Year breakeven inflation rate", "percent"),
    ("TB3MS", "3-Month Treasury Bill secondary market rate, monthly", "percent"),
    ("GS10", "10-Year Treasury constant maturity rate, monthly", "percent"),
]

# Yahoo Finance daily prices incl. dividend-adjusted close: (symbol, file name, title)
YAHOO = [
    ("SPY", "spy", "SPDR S&P 500 ETF (SPY), cap weighted"),
    ("RSP", "rsp", "Invesco S&P 500 Equal Weight ETF (RSP)"),
    ("^GSPC", "spx", "S&P 500 index (price)"),
]

# Kenneth French Data Library: (file stem, title)
FRENCH = [
    ("F-F_Research_Data_5_Factors_2x3", "Fama/French 5 factors (2x3), US, monthly and annual"),
    ("F-F_Momentum_Factor", "Momentum factor, US, monthly and annual"),
    ("F-F_Research_Data_Factors", "Fama/French 3 factors, US, since 1926, monthly and annual"),
]
FRENCH_BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FRENCH_PAGE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html"

# Damodaran: (file, title, page)
DAMODARAN = [
    ("histretSP.xls", "Historical returns on stocks, bonds and bills, US, since 1928",
     "https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histret.html"),
    ("histimpl.xls", "Implied equity risk premium, S&P 500, since 1960",
     "https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/implpr.html"),
]
DAMODARAN_BASE = "https://pages.stern.nyu.edu/~adamodar/pc/datasets/"

# Robert Shiller monthly data (mirror on GitHub, already used by data.py)
SHILLER = ("https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv",
           "https://shillerdata.com/")


# FRED sometimes answers rapid requests with 403: pause between series, retry with growing waits.
FRED_PAUSE = 2                 # seconds before each series
FRED_WAITS = (5, 10, 20)       # seconds before retry 1, 2, 3
FRED_RETRY_BUDGET = 360        # no more retries after this many seconds (job limit is 15 minutes)


def get(url, timeout=120):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get_fred(sid, deadline):
    """Download one FRED series; retries on 403, 429, server and network errors."""
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
    time.sleep(FRED_PAUSE)
    for wait in (*FRED_WAITS, None):
        try:
            return get(url, timeout=30)
        except OSError as ex:  # includes HTTPError, URLError and timeouts
            code = getattr(ex, "code", None)
            retryable = code is None or code in (403, 429) or code >= 500
            if wait is None or not retryable or time.monotonic() + wait > deadline:
                raise
            print(f"fred/{sid}: {ex}, retry in {wait}s")
            time.sleep(wait)


def write(rel, content):
    """Write file if content changed. Returns True if changed."""
    path = os.path.join(DATA, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        with open(path, "rb") as f:
            if f.read() == content:
                return False
    with open(path, "wb") as f:
        f.write(content)
    return True


def last_obs_csv(content, date_col=0):
    try:
        df = pd.read_csv(io.BytesIO(content))
        col = df.columns[date_col]
        vals = df[df.columns[-1]].replace(".", pd.NA).dropna()
        return str(df.loc[vals.index[-1], col])[:10] if len(vals) else None
    except Exception:
        return None


def entry(old, key, **fields):
    """Catalog entry; keep last_changed unless the file changed."""
    e = dict(old.get(key, {}))
    changed = fields.pop("changed")
    e.update(fields)
    if changed or "last_changed" not in e:
        e["last_changed"] = dt.date.today().isoformat()
    return e


def main():
    old = {}
    if os.path.exists(CATALOG):
        with open(CATALOG) as f:
            old = json.load(f).get("datasets", {})
    cat, errors = {}, []

    deadline = time.monotonic() + FRED_RETRY_BUDGET
    for sid, title, unit in FRED:
        key = f"fred/{sid}"
        try:
            c = get_fred(sid, deadline)
            if not c.lstrip().lower().startswith((b"observation_date", b"date")):
                raise ValueError("unexpected content")
            cat[key] = entry(old, key, changed=write(f"fred/{sid}.csv", c), file=f"data/fred/{sid}.csv",
                             title=title, unit=unit, source="Federal Reserve Bank of St. Louis, FRED",
                             source_page=f"https://fred.stlouisfed.org/series/{sid}",
                             last_observation=last_obs_csv(c))
        except Exception as ex:
            errors.append(f"{key}: {ex}")
            if key in old:
                cat[key] = old[key]

    for sym, name, title in YAHOO:
        key = f"yahoo/{name}"
        try:
            j = json.loads(get("https://query1.finance.yahoo.com/v8/finance/chart/"
                               f"{urllib.parse.quote(sym)}?period1=0&period2=9999999999&interval=1d&events=div"))
            r = j["chart"]["result"][0]
            q = r["indicators"]["quote"][0]
            adj = r["indicators"].get("adjclose", [{}])[0].get("adjclose")
            df = pd.DataFrame({"Date": pd.to_datetime(r["timestamp"], unit="s").strftime("%Y-%m-%d"),
                               "Open": q["open"], "High": q["high"], "Low": q["low"], "Close": q["close"],
                               "AdjClose": adj if adj else q["close"], "Volume": q["volume"]}).dropna(subset=["Close"])
            if len(df) < 1000:
                raise ValueError(f"only {len(df)} rows")
            c = df.to_csv(index=False, float_format="%.4f").encode()
            cat[key] = entry(old, key, changed=write(f"yahoo/{name}.csv", c), file=f"data/yahoo/{name}.csv",
                             title=title, unit="USD; AdjClose adjusted for dividends and splits", source="Yahoo Finance",
                             source_page=f"https://finance.yahoo.com/quote/{urllib.parse.quote(sym)}/history",
                             last_observation=df["Date"].iloc[-1])
        except Exception as ex:
            errors.append(f"{key}: {str(ex)[:200]}")
            if key in old:
                cat[key] = old[key]

    for stem, title in FRENCH:
        key = f"french/{stem}"
        try:
            z = zipfile.ZipFile(io.BytesIO(get(FRENCH_BASE + stem + "_CSV.zip")))
            c = z.read(z.namelist()[0])
            cat[key] = entry(old, key, changed=write(f"french/{stem}.csv", c), file=f"data/french/{stem}.csv",
                             title=title, unit="percent per period", source="Kenneth R. French Data Library",
                             source_page=FRENCH_PAGE, last_observation=None)
        except Exception as ex:
            errors.append(f"{key}: {ex}")
            if key in old:
                cat[key] = old[key]

    for fname, title, page in DAMODARAN:
        key = f"damodaran/{fname.split('.')[0]}"
        try:
            c = get(DAMODARAN_BASE + fname)
            cat[key] = entry(old, key, changed=write(f"damodaran/{fname}", c), file=f"data/damodaran/{fname}",
                             title=title, unit="see file", source="Aswath Damodaran, NYU Stern",
                             source_page=page, last_observation=None)
        except Exception as ex:
            errors.append(f"{key}: {ex}")
            if key in old:
                cat[key] = old[key]

    key = "shiller/data"
    try:
        c = get(SHILLER[0])
        cat[key] = entry(old, key, changed=write("shiller/data.csv", c), file="data/shiller/data.csv",
                         title="S&P 500 monthly price, dividends, earnings, CPI, long rate (Robert Shiller)",
                         unit="see columns", source="Robert Shiller, Online Data (GitHub mirror datasets/s-and-p-500)",
                         source_page=SHILLER[1], last_observation=last_obs_csv(c))
    except Exception as ex:
        errors.append(f"{key}: {ex}")
        if key in old:
            cat[key] = old[key]

    out = {"note": "Original files, unchanged. Check every number against source_page before publishing.",
           "datasets": dict(sorted(cat.items()))}
    os.makedirs(DATA, exist_ok=True)
    with open(CATALOG, "w") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"{len(cat)} datasets in catalog, {len(errors)} errors")
    # List of errors for the workflow (GitHub issue, picked up by Meldungen-Abgleich)
    if os.environ.get("ERRORS_FILE"):
        with open(os.environ["ERRORS_FILE"], "w") as f:
            f.write("\n".join(errors))
    for e in errors:
        print("ERROR", e)
    # Fail the run (and trigger a GitHub mail) only if more than a third of the sources failed.
    total = len(FRED) + len(YAHOO) + len(FRENCH) + len(DAMODARAN) + 1
    sys.exit(1 if len(errors) > total / 3 else 0)


if __name__ == "__main__":
    main()
