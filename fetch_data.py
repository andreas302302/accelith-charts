"""Download public data sources into data/ (runs daily as GitHub Action "Data sync").

Cloud tasks cannot reach the Federal Reserve, BLS, Yahoo Finance, Kenneth French or Damodaran directly,
but they can read this repository. This script stores the original files
unchanged and writes data/catalog.json with title, source page and data status.

Interest rates come from the Federal Reserve Board (H.15) and consumer prices from the
Bureau of Labor Statistics, both public domain. They are stored as two-column CSV under
their familiar FRED series names in data/fred/, but nothing is downloaded from FRED: its
terms do not allow storing and passing on its data.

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
import xml.etree.ElementTree as ET
import zipfile

import pandas as pd

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
CATALOG = os.path.join(DATA, "catalog.json")
UA = {"User-Agent": "Mozilla/5.0 (accelith-charts data sync; github.com/andreas302302/accelith-charts)"}

# Federal Reserve Board, H.15 Selected Interest Rates: one ZIP with the full history of all series
H15_URL = "https://www.federalreserve.gov/releases/h15/data/FRB_h15_xml.zip"
H15_PAGE = "https://www.federalreserve.gov/releases/h15/"
H15_SOURCE = "Board of Governors of the Federal Reserve System, H.15 Selected Interest Rates"

# (file name, H.15 series, title, unit)
H15 = [
    ("DGS10", "RIFLGFCY10_N.B", "10-Year Treasury yield", "percent"),
    ("DFII10", "RIFLGFCY10_XII_N.B", "10-Year TIPS real yield", "percent"),
    ("FEDFUNDS", "RIFSPFF_N.M", "Effective federal funds rate", "percent"),
    ("TB3MS", "RIFSGFSM03_N.M", "3-Month Treasury Bill secondary market rate, monthly", "percent"),
    ("GS10", "RIFLGFCY10_N.M", "10-Year Treasury constant maturity rate, monthly", "percent"),
]
# Differences of two daily H.15 series: (file name, minuend, subtrahend, title, unit)
H15_SPREADS = [
    ("T10Y2Y", "RIFLGFCY10_N.B", "RIFLGFCY02_N.B", "10-Year minus 2-Year Treasury spread", "percentage points"),
    ("T10Y3M", "RIFLGFCY10_N.B", "RIFLGFCM03_N.B", "10-Year minus 3-Month Treasury spread", "percentage points"),
    ("T10YIE", "RIFLGFCY10_N.B", "RIFLGFCY10_XII_N.B", "10-Year breakeven inflation rate", "percent"),
]

# Bureau of Labor Statistics: (file name, BLS series, title, unit, first year)
BLS = [("CPIAUCSL", "CUSR0000SA0", "US Consumer Price Index, all items", "index 1982-84=100", 1947)]
BLS_API = "https://api.bls.gov/publicAPI/v1/timeseries/data/"   # no key; 10 years per request, 25 requests a day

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


WAITS = (5, 15, 30)            # seconds before retry 1, 2, 3 (Federal Reserve and BLS)


def get(url, timeout=120, data=None):
    headers = {**UA, "Content-Type": "application/json"} if data else UA
    req = urllib.request.Request(url, headers=headers, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get_retry(url, **kw):
    """get() with retries on network, server and rate-limit errors."""
    for wait in (*WAITS, None):
        try:
            return get(url, **kw)
        except OSError as ex:  # includes HTTPError, URLError and timeouts
            code = getattr(ex, "code", None)
            if wait is None or not (code is None or code in (403, 429) or code >= 500):
                raise
            print(f"{url}: {ex}, retry in {wait}s")
            time.sleep(wait)


def parse_h15(content, wanted):
    """{series: {date: value or None}} from the H.15 ZIP (SDMX XML, read as a stream because it is large)."""
    z = zipfile.ZipFile(io.BytesIO(content))
    name = max((n for n in z.namelist() if n.lower().endswith(".xml")), key=lambda n: z.getinfo(n).file_size)
    out, sid, parent = {}, None, None
    with z.open(name) as f:
        for ev, el in ET.iterparse(f, events=("start", "end")):
            tag = el.tag.rsplit("}", 1)[-1]
            if ev == "start":
                if tag == "DataSet":
                    parent = el
                elif tag == "Series":
                    sid = el.get("SERIES_NAME")
                    if sid in wanted:
                        out[sid] = {}
            elif tag == "Obs":
                if sid in wanted:
                    ok = el.get("OBS_STATUS", "A") == "A" and float(el.get("OBS_VALUE")) != -9999
                    day = el.get("TIME_PERIOD")[:10]
                    if sid.endswith(".M"):  # month end -> first of month
                        day = day[:7] + "-01"
                    out[sid][day] = float(el.get("OBS_VALUE")) if ok else None
                el.clear()
            elif tag == "Series":
                el.clear()
                if parent is not None:
                    parent.clear()
    return out


def spread(a, b):
    """a minus b for all dates that both series have."""
    return {d: round(a[d] - b[d], 2) if a[d] is not None and b[d] is not None else None for d in a if d in b}


def get_bls(series, first_year):
    """Monthly BLS series {date: value or None} from first_year on, 10 years per request."""
    out, this_year = {}, dt.date.today().year
    for start in range(first_year, this_year + 1, 10):
        body = {"seriesid": [series], "startyear": str(start), "endyear": str(min(start + 9, this_year))}
        j = json.loads(get_retry(BLS_API, data=json.dumps(body).encode()))
        if j.get("status") != "REQUEST_SUCCEEDED":
            raise ValueError(f"BLS: {j.get('status')} {j.get('message')}")
        for o in j["Results"]["series"][0]["data"]:
            if "M01" <= o["period"] <= "M12":
                try:
                    v = float(o["value"])
                except ValueError:  # "-" = not published
                    v = None
                out[f"{o['year']}-{o['period'][1:]}-01"] = v
    return out


def stored(name):
    """Values of a stored series {date: value or None}, empty if there is no file."""
    path = os.path.join(DATA, "fred", f"{name}.csv")
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        rows = [ln.strip().split(",") for ln in f.readlines()[1:]]
    return {d: float(v) if v else None for d, v in rows}


def series_csv(name, values, digits):
    """CSV as before (observation_date,<name>); refuses clearly incomplete data."""
    before = sum(v is not None for v in stored(name).values())
    now = sum(v is not None for v in values.values())
    if now == 0 or now < 0.99 * before:
        raise ValueError(f"incomplete: {now} values, {before} stored")
    rows = [f"{d},{'' if v is None else f'{v:.{digits}f}'}" for d, v in sorted(values.items())]
    return ("\n".join([f"observation_date,{name}", *rows]) + "\n").encode()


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

    def store(name, title, unit, source, page, make, digits=2):
        key = f"fred/{name}"
        try:
            c = series_csv(name, make(), digits)
            cat[key] = entry(old, key, changed=write(f"fred/{name}.csv", c), file=f"data/fred/{name}.csv",
                             title=title, unit=unit, source=source, source_page=page, last_observation=last_obs_csv(c))
        except Exception as ex:
            errors.append(f"{key}: {type(ex).__name__} {ex}")
            if key in old:
                cat[key] = old[key]

    try:
        h15 = parse_h15(get_retry(H15_URL, timeout=300),
                        {s for _, s, _, _ in H15} | {s for _, a, b, _, _ in H15_SPREADS for s in (a, b)})
    except Exception as ex:
        print("H.15:", ex)
        h15, h15_error = {}, f"H.15 download failed: {ex}"
    else:
        h15_error = "series missing in H.15 file"

    def h15_series(s):
        if s not in h15:
            raise ValueError(f"{s}: {h15_error}")
        return h15[s]

    for name, s, title, unit in H15:
        store(name, title, unit, H15_SOURCE, H15_PAGE, lambda: h15_series(s))
    for name, a, b, title, unit in H15_SPREADS:
        store(name, title, unit, H15_SOURCE + "; difference calculated by Accelith", H15_PAGE,
              lambda: spread(h15_series(a), h15_series(b)))

    for name, s, title, unit, first_year in BLS:
        # Full history once (or with BLS_FULL=1), afterwards the last 10 years: saves requests,
        # and BLS revises seasonally adjusted values for five years at most.
        def cpi():
            source = old.get(f"fred/{name}", {}).get("source", "")
            if os.environ.get("BLS_FULL") or "Labor Statistics" not in source:
                return get_bls(s, first_year)
            return {**stored(name), **get_bls(s, dt.date.today().year - 9)}
        store(name, title, unit, "U.S. Bureau of Labor Statistics", f"https://data.bls.gov/timeseries/{s}", cpi, digits=3)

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
    total = len(H15) + len(H15_SPREADS) + len(BLS) + len(YAHOO) + len(FRENCH) + len(DAMODARAN) + 1
    sys.exit(1 if len(errors) > total / 3 else 0)


if __name__ == "__main__":
    main()
