-- Analysis queries for the Sydney rental market project.
-- Run all of them with:  python src/run_queries.py
-- SQLite has no MEDIAN, so medians use the window-function pattern below.

-- name: monthly_median_rent
-- Median weekly rent per month across Greater Sydney, with volume.
WITH ranked AS (
    SELECT month, weekly_rent,
           ROW_NUMBER() OVER (PARTITION BY month ORDER BY weekly_rent) AS rn,
           COUNT(*)     OVER (PARTITION BY month)                      AS n
    FROM sydney
)
SELECT month, n AS lodgements, AVG(weekly_rent) AS median_rent
FROM ranked
WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY month
ORDER BY month;

-- name: median_by_dwelling_and_beds
-- Median rent by dwelling type and bedroom count (latest 12 months).
WITH recent AS (
    SELECT * FROM sydney
    WHERE lodgement_date >= DATE((SELECT MAX(lodgement_date) FROM sydney), '-12 months')
      AND bedrooms BETWEEN 0 AND 4
),
ranked AS (
    SELECT dwelling_type, bedrooms, weekly_rent,
           ROW_NUMBER() OVER (PARTITION BY dwelling_type, bedrooms ORDER BY weekly_rent) AS rn,
           COUNT(*)     OVER (PARTITION BY dwelling_type, bedrooms)                      AS n
    FROM recent
)
SELECT dwelling_type, bedrooms, n AS lodgements, AVG(weekly_rent) AS median_rent
FROM ranked
WHERE rn IN ((n + 1) / 2, (n + 2) / 2) AND n >= 30
GROUP BY dwelling_type, bedrooms
ORDER BY dwelling_type, bedrooms;

-- name: fastest_rising_postcodes
-- Postcodes with the largest year-on-year change in median 2-bed unit rent.
WITH units AS (
    SELECT postcode, year, weekly_rent FROM sydney
    WHERE dwelling_type = 'Flat/Unit' AND bedrooms = 2
),
ranked AS (
    SELECT postcode, year, weekly_rent,
           ROW_NUMBER() OVER (PARTITION BY postcode, year ORDER BY weekly_rent) AS rn,
           COUNT(*)     OVER (PARTITION BY postcode, year)                      AS n
    FROM units
),
medians AS (
    SELECT postcode, year, MAX(n) AS n, AVG(weekly_rent) AS median_rent
    FROM ranked WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
    GROUP BY postcode, year
),
yoy AS (
    SELECT cur.postcode, cur.year,
           prev.median_rent AS prev_median, cur.median_rent AS cur_median,
           ROUND(100.0 * (cur.median_rent - prev.median_rent) / prev.median_rent, 1) AS pct_change
    FROM medians cur
    JOIN medians prev ON prev.postcode = cur.postcode AND prev.year = cur.year - 1
    WHERE cur.n >= 20 AND prev.n >= 20          -- ignore thin postcodes
)
SELECT * FROM yoy
WHERE year = (SELECT MAX(year) FROM yoy)
ORDER BY pct_change DESC
LIMIT 15;

-- name: market_activity_by_postcode
-- Busiest rental postcodes in the latest year (a proxy for turnover/supply).
SELECT postcode, COUNT(*) AS lodgements,
       ROUND(AVG(weekly_rent), 0) AS mean_rent
FROM sydney
WHERE year = (SELECT MAX(year) FROM sydney)
GROUP BY postcode
ORDER BY lodgements DESC
LIMIT 15;
