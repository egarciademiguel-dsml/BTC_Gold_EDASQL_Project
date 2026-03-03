from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_INTERIM = PROJECT_ROOT / "data" / "interim"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"

BTC_GLOB = "btc_usdt_kucoin_*.csv"
GOLD_FILE = "XAUUSD.csv"

MASTER_OUT = DATA_PROCESSED / "market_master_daily.csv"
