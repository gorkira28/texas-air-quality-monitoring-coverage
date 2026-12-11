# Texas air quality and monitoring coverage

In 38 Texas counties with AQI observations on at least 90% of days in each year, days with AQI above 100 rose from **2.41 per 100 observed days in 2023** to **3.35 in 2024**, then fell to **2.08 in 2025**. The 2024 peak appeared at all four coverage thresholds. The direction of change from 2023 to 2025 depended on the coverage rule.

![Two panels show the 2024 peak across coverage thresholds and compare 2023 to 2025 in ten counties. El Paso has the highest 2025 rate in the 90% coverage cohort.](outputs/texas_aqi_coverage.png)

## Decision and audience

Which changes persist when public-health and environmental teams compare the same monitored counties over time? The analysis can help staff prioritize review of local trends and monitoring coverage before interpreting a statewide-looking summary. For example, El Paso had 63 days above 100 in 2025 out of 365 observed, the most among the 38 matched counties that year.

The project builds a county-year panel in SQLite, independently counts records in Python and reconciles all 135 observed county-years against EPA's separate annual product. It also produces a coverage sensitivity table and an audit of the pollutant EPA identified as defining each day’s reported AQI.

## Run it

Use Python 3.11 or 3.12. From the repository root, create and activate a virtual environment, then run:

```text
python -m pip install -r requirements.txt
python analyze.py
```

The script downloads six EPA archives to the ignored `.cache/` folder and writes four tables/manifests and the figure to `outputs/`. Use `--cache PATH` to select an archive directory. Keep the six original ZIPs for exact reruns. EPA may revise its historical files, and [the SHA-256 manifest](outputs/source_manifest.json) identifies the precise bytes used in this analysis.

## Interpretation

- EPA classifies AQI 101–150 as unhealthy for sensitive groups. The outcome includes all values above 100, including more severe categories. [AirNow AQI guide](https://document.airnow.gov/air-quality-index-aqi-basics.pdf)
- The pooled rate weights each observed county-day equally and reflects available monitoring. Monitor locations, which pollutants are measured, and observation patterns can shift even in a fixed county cohort.
- Among 12 counties with every day observed in all three years, the 2025 rate was 4.70, close to the 2023 rate of 4.66. The narrower cohort has a different mix of monitored counties.
- No individual exposure, health outcome, attribution or regulatory-compliance assessment was made. Missing observations widen the bounds on calendar-day rates.

See the [methods, field dictionary and review checklist](docs/METHODS_AND_REVIEW.md), [website case study](docs/WEBSITE_CASE_STUDY.md), and [LinkedIn draft](docs/LINKEDIN_POST_DRAFT.md). Code is covered by the [MIT license](LICENSE). The source is [EPA AirData](https://aqs.epa.gov/aqsweb/airdata/download_files.html).
