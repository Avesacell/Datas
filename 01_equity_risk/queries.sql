CREATE VIEW annual_returns AS
WITH ranked AS (
    SELECT ticker, company, substr(date, 1, 4) AS year, price,
           ROW_NUMBER() OVER (PARTITION BY ticker, substr(date, 1, 4) ORDER BY date DESC) AS rn
    FROM prices
),
year_end AS (
    SELECT ticker, company, year, price FROM ranked WHERE rn = 1
),
lagged AS (
    SELECT ticker, company, year, price,
           LAG(price) OVER (PARTITION BY ticker ORDER BY year) AS previous,
           LAG(year) OVER (PARTITION BY ticker ORDER BY year) AS previous_year
    FROM year_end
)
SELECT ticker, company, CAST(year AS INTEGER) AS year, price / previous - 1 AS annual_return
FROM lagged
WHERE CAST(year AS INTEGER) = CAST(previous_year AS INTEGER) + 1 AND year < '2022';

CREATE VIEW max_drawdown AS
WITH peaks AS (
    SELECT ticker, company, date, price,
           MAX(price) OVER (PARTITION BY ticker ORDER BY date) AS peak
    FROM prices
),
drawdowns AS (
    SELECT ticker, company, date, price / peak - 1 AS drawdown,
           ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY price / peak) AS rn
    FROM peaks
)
SELECT company, drawdown AS worst_drawdown, date AS trough_date
FROM drawdowns
WHERE rn = 1
ORDER BY drawdown;

CREATE VIEW leaders AS
WITH ranked AS (
    SELECT year, company, annual_return,
           RANK() OVER (PARTITION BY year ORDER BY annual_return DESC) AS position
    FROM annual_returns
    WHERE ticker NOT LIKE '^%'
)
SELECT company, COUNT(*) AS years_ranked_first, AVG(annual_return) AS mean_return_in_those_years
FROM ranked
WHERE position = 1
GROUP BY company
ORDER BY years_ranked_first DESC, company;
