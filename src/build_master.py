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
    files = sorted(glob.glob(str(raw_dir / BTC_GLOB)))
    if not files:
        raise FileNotFoundError(f"No BTC files found in {raw_dir} matching {BTC_GLOB}")
    frames = [pd.read_csv(f) for f in files]
    btc = pd.concat(frames, ignore_index=True)
    # Expect columns: timestamp, open, high, low, close, volume, datetime
    expected = {"open", "high", "low", "close", "volume", "datetime"}
    missing = expected - set(map(str.lower, btc.columns))
    # Some files may use lowercase already; normalize columns
    btc.columns = [c.strip().lower() for c in btc.columns]
    if not expected.issubset(set(btc.columns)):
        raise ValueError(f"BTC columns missing. Expected at least {expected}. Found {set(btc.columns)}")
    return btc


def build_btc_daily(btc_1m: pd.DataFrame) -> pd.DataFrame:
    btc_1m["datetime"] = ensure_datetime_utc(btc_1m["datetime"])
    btc_1m = btc_1m.set_index("datetime").sort_index()

    ohlcv = btc_1m.resample("D").agg(
        btc_open=("open", "first"),
        btc_high=("high", "max"),
        btc_low=("low", "min"),
        btc_close=("close", "last"),
        btc_volume=("volume", "sum"),
    ).dropna()

    ohlcv = ohlcv.reset_index().rename(columns={"datetime": "date"})
    ohlcv["date"] = pd.to_datetime(ohlcv["date"]).dt.date
    return ohlcv


def load_gold(raw_dir: Path) -> pd.DataFrame:
    path = raw_dir / GOLD_FILE
    if not path.exists():
        raise FileNotFoundError(f"Gold file not found: {path}")
    gold = pd.read_csv(path)
    gold.columns = [c.strip() for c in gold.columns]
    if "Date" not in gold.columns and "date" not in [c.lower() for c in gold.columns]:
        raise ValueError("Gold file must include a Date column.")

    # Standardize
    if "Date" in gold.columns:
        gold = gold.rename(columns={"Date": "date"})
    elif "date" in gold.columns:
        pass
    # Find close column
    close_col = None
    for c in gold.columns:
        if c.lower() == "close":
            close_col = c
            break
        if c.lower() in {"price", "gold_close", "close_price"}:
            close_col = c
            break
    if close_col is None:
        raise ValueError("Gold file must include a Close (or Price) column.")
    gold = gold.rename(columns={close_col: "gold_close"})

    gold["date"] = pd.to_datetime(gold["date"], errors="coerce").dt.date
    gold = gold.dropna(subset=["date", "gold_close"])
    gold = gold[["date", "gold_close"]].copy()
    return gold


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


if __name__ == "__main__":
    main()
