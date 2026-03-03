-- Create table for the consolidated daily dataset
-- Adjust types for your DB engine as needed (MySQL/Postgres/SQLite)

CREATE TABLE IF NOT EXISTS market_master_daily (
  date       DATE PRIMARY KEY,
  btc_open   DOUBLE,
  btc_high   DOUBLE,
  btc_low    DOUBLE,
  btc_close  DOUBLE,
  btc_volume DOUBLE,
  gold_close DOUBLE
);
