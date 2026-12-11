# Methods and publication review

## Data and checks

EPA AirData daily and annual county AQI ZIPs for 2023–2025, retrieved December 11, 2026. The three latest complete calendar years in this analysis exclude partial 2026 data. The daily parser filters Texas by state code 48, keeps five-digit county FIPS as text, parses dates and integer AQI, and checks stable county names. SQLite rejects duplicate county-days and negative values. A second Python count and the independent EPA annual file both match every observed county-year on observed days and AQI above 100. Defining pollutant counts sum to the above-100 total. See [EPA AQI data documentation](https://aqs.epa.gov/aqsweb/documents/aqi/aqi_data.html) and the [source manifest](../outputs/source_manifest.json).

## Design and dictionary

- `fips`, `county`, `year` identify a row of [county_year.csv](../outputs/county_year.csv). The grid includes each Texas county present in any of the three extracts and each study year.
- `days` is the possible count (365, or 366 in 2024). `observed` counts dates with an EPA county AQI. `above_100` counts AQI values strictly greater than 100.
- `coverage` divides observed by possible days. `per_100_observed` divides high days by observed days and multiplies by 100. Missing county-year rates stay blank. `matched_90` marks counties meeting 90% every year.
- `lower_calendar_pct` assigns zero unobserved days to AQI above 100. `upper_calendar_pct` assigns every unobserved day above 100. These worst-case bounds quantify missing-day uncertainty and are not confidence intervals.
- [coverage_sensitivity.csv](../outputs/coverage_sensitivity.csv) groups fixed county cohorts by minimum annual coverage of 75%, 90%, 95% and 100%. Pooled rates use sums of daily counts, so larger populations do not receive extra weight. Cohort bounds use the pooled calendar denominator.
- [defining_pollutants.csv](../outputs/defining_pollutants.csv) counts high county-days by the EPA defining parameter, FIPS and year. `days` here counts only dates above 100. Co-occurring pollutants cannot be inferred from the single defining parameter.

## Findings and limits

In the primary cohort, EPA designated PM2.5 on 168 of 459 high-AQI county-days in 2024, compared with 29 of 330 in 2023. This is a description of the reported defining pollutant and does not identify the source of pollution. The 2024 and 2025 cohort missing-day bounds overlap (3.30–4.72% and 2.05–3.47%), so the observed-rate decline need not hold under extreme missing-day assignments. Weather, monitor or pollutant coverage, differing EPA reporting practices, and later revisions can affect comparisons. The project uses public county aggregates and does not identify individuals. Avoid describing excluded counties as low-risk or applying county values to households.

## Publication checklist

- [ ] Review the denominator, coverage threshold and missing-day bounds.
- [ ] Review the [chart](../outputs/texas_aqi_coverage.png), website copy and LinkedIn draft.
- [ ] Approve the repository and website updates. Specify any desired profile pin or LinkedIn posting separately.

**GitHub proposal.** Public repo `texas-air-quality-monitoring-coverage`. Description: “Coverage-aware analysis of Texas county air quality, 2023–2025, using EPA AirData, SQLite and Python.” Topics: `air-quality`, `environmental-health`, `epa`, `texas`, `sqlite`, `python`, `public-health`, `data-quality`, `data-visualization`.

**Profile audit.** The [GitHub profile](https://github.com/gorkira28) already links to the portfolio and features the wastewater benchmark. Keep the existing role-focused bio and website fields. Once published, consider replacing the provisional overdose pin with this project to add environmental-health and SQLite breadth. Keep the pending project out of the public Featured list until publication.

**Exact file inventory.** `README.md`, `LICENSE`, `CITATION.cff`, `.gitignore`, `requirements.txt`, `analyze.py`, `sql/coverage.sql`, `docs/METHODS_AND_REVIEW.md`, `docs/WEBSITE_CASE_STUDY.md`, `docs/LINKEDIN_POST_DRAFT.md`, `outputs/county_year.csv`, `outputs/defining_pollutants.csv`, `outputs/coverage_sensitivity.csv`, `outputs/source_manifest.json`, and `outputs/texas_aqi_coverage.png`. Six raw ZIPs are cached locally and excluded from Git.
