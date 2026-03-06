-- =========================================================
-- BUSINESS QUESTION 1
-- How did the average, minimum, and maximum gold price evolve by year?
--
-- Reasoning:
-- This query summarizes the yearly behavior of gold prices.
-- It helps identify whether gold remained stable or experienced
-- large changes across different years.
-- =========================================================
SELECT
    strftime('%Y', date) AS year,       -- Extract year from the date column
    AVG(gold_close) AS mean_gold,       -- Average gold closing price in that year
    MIN(gold_close) AS min_gold,        -- Lowest gold closing price in that year
    MAX(gold_close) AS max_gold         -- Highest gold closing price in that year
FROM market_master_daily
GROUP BY year                           -- One row per year
ORDER BY year;                          -- Sort results chronologically


-- =========================================================
-- BUSINESS QUESTION 2
-- How did the average, minimum, and maximum BTC price evolve by year?
--
-- Reasoning:
-- This query provides the same annual summary as the previous one,
-- but for Bitcoin. It allows a direct comparison of yearly price
-- ranges between BTC and gold.
-- =========================================================
SELECT
    strftime('%Y', date) AS year,       -- Extract year from the date column
    AVG(btc_close) AS mean_btc,         -- Average BTC closing price in that year
    MIN(btc_close) AS min_btc,          -- Lowest BTC closing price in that year
    MAX(btc_close) AS max_btc           -- Highest BTC closing price in that year
FROM market_master_daily
GROUP BY year                           -- One row per year
ORDER BY year;                          -- Sort results chronologically


-- =========================================================
-- BUSINESS QUESTION 3
-- Which asset is more volatile: BTC or gold?
--
-- Reasoning:
-- Volatility measures how much returns fluctuate around their mean.
-- SQLite does not provide STDDEV() by default, so volatility is
-- computed manually using:
--
-- volatility = sqrt( E[X^2] - (E[X])^2 )
--
-- where:
-- E[X^2] = average squared return
-- E[X]   = average return
-- =========================================================
SELECT
    SQRT(AVG(btc_ret_sq) - POWER(AVG(btc_ret), 2)) AS btc_volatility,
    SQRT(AVG(gold_ret_sq) - POWER(AVG(gold_ret), 2)) AS gold_volatility
FROM market_return_features;


-- =========================================================
-- BUSINESS QUESTION 4
-- Is the return distribution of BTC or gold more asymmetric?
--
-- Reasoning:
-- Skewness measures asymmetry of a distribution.
-- Positive skewness means a longer right tail (large positive returns).
-- Negative skewness means a longer left tail (large negative returns).
--
-- Here skewness is approximated with:
--
-- skewness = E[X^3] / (E[X^2])^(3/2)
--
-- using the precomputed cubic and squared returns from the
-- market_return_features table.
-- =========================================================
SELECT
    AVG(btc_ret_cu) / POWER(AVG(btc_ret_sq), 1.5) AS btc_skewness,
    AVG(gold_ret_cu) / POWER(AVG(gold_ret_sq), 1.5) AS gold_skewness
FROM market_return_features;


-- =========================================================
-- BUSINESS QUESTION 5
-- Which asset has fatter tails: BTC or gold?
--
-- Reasoning:
-- Kurtosis measures how heavy the tails of a distribution are.
-- Higher kurtosis means more extreme values occur relative to a
-- normal distribution.
--
-- Here kurtosis is approximated with:
--
-- kurtosis = E[X^4] / (E[X^2])^2
--
-- A normal distribution has kurtosis close to 3.
-- =========================================================
SELECT
    AVG(btc_ret_qt) / POWER(AVG(btc_ret_sq), 2) AS btc_kurtosis,
    AVG(gold_ret_qt) / POWER(AVG(gold_ret_sq), 2) AS gold_kurtosis
FROM market_return_features;


-- =========================================================
-- BUSINESS QUESTION 6
-- Do BTC and gold move together or in opposite directions?
--
-- Reasoning:
-- Correlation measures the strength and direction of the linear
-- relationship between two variables.
--
-- Formula:
-- correlation = cov(X,Y) / (std(X) * std(Y))
--
-- In this query:
-- - btc_gold_cross stores X*Y
-- - btc_ret_sq and gold_ret_sq are used to compute standard deviations
--
-- Interpretation:
-- +1  -> perfect positive correlation
--  0  -> no linear relationship
-- -1  -> perfect negative correlation
-- =========================================================
SELECT
    (
        AVG(btc_gold_cross) - AVG(btc_ret) * AVG(gold_ret)
    ) /
    (
        SQRT(AVG(btc_ret_sq) - POWER(AVG(btc_ret), 2)) *
        SQRT(AVG(gold_ret_sq) - POWER(AVG(gold_ret), 2))
    ) AS btc_gold_correlation
FROM market_return_features;


-- =========================================================
-- BUSINESS QUESTION 7
-- How does gold behave when BTC crashes?
--
-- Reasoning:
-- A BTC crash is defined here as a daily BTC return below -5%.
-- The query computes the average gold return on those BTC crash days.
--
-- This is useful for testing whether gold behaves like a safe haven
-- when Bitcoin experiences large negative shocks.
-- =========================================================
SELECT
    ROUND(AVG(gold_ret), 5) AS avg_gold_return_during_btc_crash
FROM market_return_features
WHERE btc_ret < -0.05;                  -- BTC crash threshold = -5%


-- =========================================================
-- BUSINESS QUESTION 8
-- How does BTC behave when gold crashes?
--
-- Reasoning:
-- A gold crash is defined here as a daily gold return below -2%.
-- The query computes the average BTC return on those gold crash days.
--
-- A less negative threshold is used for gold because gold is much
-- less volatile than BTC, so a -5% move would be too rare.
-- =========================================================
SELECT
    ROUND(AVG(btc_ret), 5) AS avg_btc_return_during_gold_crash
FROM market_return_features
WHERE gold_ret < -0.02;                 -- Gold crash threshold = -2%


-- =========================================================
-- BUSINESS QUESTION 9
-- How frequent are BTC crash days?
--
-- Reasoning:
-- This query counts how many days qualify as BTC crash days
-- and what percentage of the total sample they represent.
--
-- Crash definition:
-- BTC return < -5%
-- =========================================================
SELECT
    COUNT(*) AS crash_days,             -- Number of BTC crash days
    (SELECT COUNT(*) FROM market_return_features) AS total_days,
    ROUND(
        100.0 * COUNT(*) /
        (SELECT COUNT(*) FROM market_return_features),
        2
    ) AS crash_percentage               -- Crash days as percentage of all days
FROM market_return_features
WHERE btc_ret < -0.05;


-- =========================================================
-- BUSINESS QUESTION 10
-- How frequent are gold crash days?
--
-- Reasoning:
-- This query counts how many days qualify as gold crash days
-- and what percentage of the total sample they represent.
--
-- Crash definition:
-- Gold return < -2%
-- =========================================================
SELECT
    COUNT(*) AS crash_days,             -- Number of gold crash days
    (SELECT COUNT(*) FROM market_return_features) AS total_days,
    ROUND(
        100.0 * COUNT(*) /
        (SELECT COUNT(*) FROM market_return_features),
        2
    ) AS crash_percentage               -- Crash days as percentage of all days
FROM market_return_features
WHERE gold_ret < -0.02;


-- =========================================================
-- BUSINESS QUESTION 11
-- How frequent are gold rally days?
--
-- Reasoning:
-- A rally is the opposite of a crash: a large positive return.
-- This query counts how many gold rally days there are and what
-- percentage of the full sample they represent.
--
-- Rally definition:
-- Gold return > +2%
-- =========================================================
SELECT
    COUNT(*) AS rally_days,             -- Number of gold rally days
    (SELECT COUNT(*) FROM market_return_features) AS total_days,
    ROUND(
        100.0 * COUNT(*) /
        (SELECT COUNT(*) FROM market_return_features),
        2
    ) AS rally_percentage               -- Rally days as percentage of all days
FROM market_return_features
WHERE gold_ret > 0.02;