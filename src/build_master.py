"""Build a single daily master table from KuCoin BTC 1-minute CSVs + XAUUSD.

Outputs:
- data/interim/btc_1m_all.parquet (optional)
- data/interim/btc_daily.csv
- data/processed/market_master_daily.csv
"""

from __future__ import annotations

import glob
from pathlib import Path
import pandas as pd

from .config import DATA_RAW, DATA_INTERIM, MASTER_OUT, BTC_GLOB, GOLD_FILE
from .utils import ensure_datetime_utc


def load_btc_1m(raw_dir: Path) -> pd.DataFrame:
    # Find every year's BTC USDT dataset creating a list using glob.glob(). Sorted chronologically
    files = sorted(glob.glob(str(raw_dir / BTC_GLOB)))
    # Error handling
    if not files:
        raise FileNotFoundError(f"No BTC files found in {raw_dir} matching {BTC_GLOB}")
    # Create data frames from the list "files".
    frames = [pd.read_csv(f) for f in files]
    # "btc"=actual data frame joining all the frames.
    btc = pd.concat(frames, ignore_index=True)
    """ Summary: 
    - argument: raw_dir = raw data path. raw_dir = DATA_RAW (config.py)
    - find and create a list with files matching btc_usdt_kucoin_* (* being wild card)
    - read each element in the list into a data frame
    - concat to unite them
    """
    # Expect columns: timestamp, open, high, low, close, volume, datetime
    expected = {"open", "high", "low", "close", "volume", "datetime"}
    missing = expected - set(map(str.lower, btc.columns))
    # Some files may use lowercase already; normalize columns
    btc.columns = [c.strip().lower() for c in btc.columns]
    # The data frame btc (just created) has, at least, the expected columns
    if not expected.issubset(set(btc.columns)):
        raise ValueError(f"BTC columns missing. Expected at least {expected}. Found {set(btc.columns)}")
    return btc


def build_btc_daily(btc_1m: pd.DataFrame) -> pd.DataFrame:
    # Normalize into datetime format UTC
    btc_1m["datetime"] = ensure_datetime_utc(btc_1m["datetime"])
    # Make datetime the index (in chronological order)
    btc_1m = btc_1m.set_index("datetime").sort_index()
    # Reshape the sample time from 1 min to 1 day ("D", in UTC format). agg() as take the open value as first, high as max, and so on. Dropna in case there is no values for that day
    ohlcv = btc_1m.resample("D").agg(
        btc_open=("open", "first"),
        btc_high=("high", "max"),
        btc_low=("low", "min"),
        btc_close=("close", "last"),
        btc_volume=("volume", "sum"),
    ).dropna()
    # Reset index as the datetime sampling has changed. Merging dataframse require columns. Rename it into date (as datetime=day now)
    ohlcv = ohlcv.reset_index().rename(columns={"datetime": "date"})
    # Date column is a day type now (without hours and minutes)
    ohlcv["date"] = pd.to_datetime(ohlcv["date"]).dt.date
    return ohlcv


def load_gold(raw_dir: Path) -> pd.DataFrame:
    path = raw_dir / GOLD_FILE
    if not path.exists():
        raise FileNotFoundError(f"Gold file not found: {path}")

    # Your XAUUSD.csv is whitespace-separated (not comma-separated)
    gold = pd.read_csv(path, sep=r"\s+", engine="python")

    # Expect columns: Date Timestamp Open High Low Close Volume
    required = {"Date", "Timestamp", "Close"}
    if not required.issubset(set(gold.columns)):
        raise ValueError(f"Gold file columns unexpected. Found: {list(gold.columns)}")

    # Build UTC datetime from Date + Timestamp
    # Date format: YYYYMMDD, Timestamp: HH:MM:SS
    dt = pd.to_datetime(
        gold["Date"].astype(str) + " " + gold["Timestamp"].astype(str),
        format="%Y%m%d %H:%M:%S",
        errors="coerce",
        utc=True,
    )
    if dt.isna().any():
        raise ValueError("Gold datetime parsing failed for some rows.")

    gold = gold.assign(datetime=dt).set_index("datetime").sort_index()

    # Resample to daily close
    gold_daily = gold.resample("D").agg(gold_close=("Close", "last")).dropna()

    gold_daily = gold_daily.reset_index()
    gold_daily["date"] = pd.to_datetime(gold_daily["datetime"]).dt.date
    gold_daily = gold_daily[["date", "gold_close"]].copy()

    return gold_daily

"""
raw BTC CSVs
        ↓
load_btc_1m
        ↓
build_btc_daily
        ↓
btc_daily.csv

raw gold dataset
        ↓
load_gold
        ↓
merge BTC + gold
        ↓
market_master_daily.csv
"""

def main() -> None:
    DATA_INTERIM.mkdir(parents=True, exist_ok=True)
    btc_1m = load_btc_1m(DATA_RAW)
    btc_daily = build_btc_daily(btc_1m)
    btc_daily_path = DATA_INTERIM / "btc_daily.csv"
    btc_daily.to_csv(btc_daily_path, index=False)

    gold = load_gold(DATA_RAW)

    master = btc_daily.merge(gold, on="date", how="inner").sort_values("date")
    MASTER_OUT.parent.mkdir(parents=True, exist_ok=True)
    master.to_csv(MASTER_OUT, index=False)

    print(f"Wrote BTC daily: {btc_daily_path}")
    print(f"Wrote master table: {MASTER_OUT} ({len(master)} rows)")

# Execution guard. Main() only runs if this file is executed directly.
if __name__ == "__main__":
    main()
