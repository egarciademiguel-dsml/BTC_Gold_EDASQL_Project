# BTC–Gold Safe Haven (EDA + SQL)

This project builds a single **daily master table** from:
- BTC/USDT KuCoin 1-minute OHLCV (2018–2025 split by year CSVs)
- Gold XAUUSD daily (CSV)

Then it performs:
- Python EDA (returns, vol, rolling corr, drawdowns)
- SQL business queries on the consolidated table

## Project structure
- `data/raw/`      : input CSVs (keep raw)
- `data/interim/`  : intermediate outputs (btc_1m_all, btc_daily, etc.)
- `data/processed/`: **final** table: `market_master_daily.csv`
- `notebooks/`     : notebooks (build + EDA + safe-haven)
- `sql/`           : schema + business queries
- `src/`           : reusable Python modules
- `reports/`       : figures + report draft

## Quickstart (Windows PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m ipykernel install --user --name btc-gold-safehaven --display-name "Python (btc-gold-safehaven)"
```

## Raw inputs expected in `data/raw/`
- `btc_usdt_kucoin_2018.csv` ... `btc_usdt_kucoin_2025.csv`
- `XAUUSD.csv`

## Build the master table
```bash
python -m src.build_master
```
# Check
Run "notebooks/01_build_master_check.ipynb"

Section 1 — Descriptive analysis

Volatility comparison

Extreme return frequency

Largest gains and losses

Section 2 — Market structure

Monthly volatility

BTC–gold correlation

Section 3 — Safe-haven behavior

Gold performance during BTC crashes

Gold during BTC rallies

Section 4 — Risk-adjusted performance

Sharpe ratio

Return streaks

Maximum drawdown
