# LinkedIn draft for Kira Gor

## Draft

2024 had the highest rate of days above AQI 100 across all four monitoring thresholds I tested in Texas.

I used EPA AirData to compare the same counties from 2023 through 2025. In the 38 counties with AQI readings on at least 90% of days each year, the rate was 2.41 days above 100 per 100 observed days in 2023, 3.35 in 2024 and 2.08 in 2025.

The 2023-to-2025 comparison was more sensitive. Among the 12 counties with a reading every day, the rate moved from 4.66 to 4.70. That cutoff changes which counties are represented, so I included the sample size next to each rate.

I built the comparison in SQLite and Python and checked 135 county-years against EPA's published annual totals. The chart shows the four coverage rules side by side and gives the county examples their own panel.

When you review a county air-quality trend, what minimum reporting coverage would you want to see?

#EnvironmentalHealth #PublicHealth

## Review notes

The draft uses a numerical year-over-year opening. Alternate openings for review:

- Local burden: “El Paso recorded 63 days above AQI 100 in 2025.”
- Data quality: “135 Texas county-years matched between the EPA daily and annual AQI products.”

Suggested attachment: [coverage chart](../outputs/texas_aqi_coverage.png). Proposed first comment upon approval: “The project includes the SQLite queries, Python workflow and coverage checks: https://github.com/gorkira28/texas-air-quality-monitoring-coverage”.
