CREATE TABLE daily (
  fips TEXT NOT NULL, county TEXT NOT NULL, day TEXT NOT NULL,
  year INTEGER NOT NULL, aqi INTEGER NOT NULL CHECK (aqi >= 0),
  pollutant TEXT NOT NULL, PRIMARY KEY (fips, day)
);

CREATE VIEW county_year AS
WITH counties AS (SELECT fips, MIN(county) AS county FROM daily GROUP BY fips),
counts AS (
  SELECT fips, year, COUNT(*) AS observed, SUM(aqi > 100) AS above_100
  FROM daily GROUP BY fips, year
)
SELECT c.fips, c.county, y.year, y.days,
       COALESCE(n.observed, 0) AS observed, COALESCE(n.above_100, 0) AS above_100,
       1.0 * COALESCE(n.observed, 0) / y.days AS coverage,
       100.0 * n.above_100 / NULLIF(n.observed, 0) AS per_100_observed,
       100.0 * COALESCE(n.above_100, 0) / y.days AS lower_calendar_pct,
       100.0 * (COALESCE(n.above_100, 0) + y.days - COALESCE(n.observed, 0))
          / y.days AS upper_calendar_pct
FROM counties c CROSS JOIN years y LEFT JOIN counts n
ON n.fips = c.fips AND n.year = y.year;
