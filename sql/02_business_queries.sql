-- Example business questions (fill/extend as needed)

-- 1) Date range coverage
SELECT MIN(date) AS start_date, MAX(date) AS end_date, COUNT(*) AS n_days
FROM market_master_daily;

-- 2) Basic descriptive stats (BTC close)
SELECT
  AVG(btc_close) AS mean_btc,
  MIN(btc_close) AS min_btc,
  MAX(btc_close) AS max_btc
FROM market_master_daily;

-- 3) Basic descriptive stats (Gold close)
SELECT
  AVG(gold_close) AS mean_gold,
  MIN(gold_close) AS min_gold,
  MAX(gold_close) AS max_gold
FROM market_master_daily;

-- NOTE: returns/rolling metrics are typically easier in Python unless your SQL dialect supports window functions extensively.
