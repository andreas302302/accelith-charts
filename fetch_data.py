"""Download public data sources into data/ (runs daily as GitHub Action "Data sync").

Cloud tasks cannot reach FRED, Stooq, Kenneth French or Damodaran directly,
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
]

# Stooq daily prices: (symbol, title)
STOOQ = [
    ("spy.us", "SPDR S&P 500 ETF (SPY), cap weighted"),
    ("rsp.us", "Invesco S&P 500 Equal Weight ETF (RSP)"),
    ("^spx", "S&P 500 index (price)"),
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


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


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

    for sid, title, unit in FRED:
        key = f"fred/{sid}"
        try:
            c = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}")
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

    for sym, title in STOOQ:
        name = sym.replace("^", "").replace(".", "_")
        key = f"stooq/{name}"
        try:
            c = get(f"https://stooq.com/q/d/l/?s={sym}&i=d")
            if not c.startswith(b"Date"):
                raise ValueError(c[:80].decode(errors="replace"))
            cat[key] = entry(old, key, changed=write(f"stooq/{name}.csv", c), file=f"data/stooq/{name}.csv",
                             title=title, unit="price (close, not adjusted for dividends)", source="Stooq",
                             source_page=f"https://stooq.com/q/?s={sym}", last_observation=last_obs_csv(c))
        except Exception as ex:
            errors.append(f"{key}: {ex}")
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
    total = len(FRED) + len(STOOQ) + len(FRENCH) + len(DAMODARAN) + 1
    sys.exit(1 if len(errors) > total / 3 else 0)


if __name__ == "__main__":
    main()
