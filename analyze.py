"""Fetch EPA files and build a coverage-aware Texas AQI comparison."""
import argparse
import calendar
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from datetime import date
from io import BytesIO, TextIOWrapper
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
BASE = "https://aqs.epa.gov/aqsweb/airdata/"
YEARS = (2023, 2024, 2025)
ANNUAL_HIGH = ["Unhealthy for Sensitive Groups Days", "Unhealthy Days",
               "Very Unhealthy Days", "Hazardous Days"]


def source_rows(period, year, cache, manifest):
    stem = f"{period}_aqi_by_county_{year}"
    url = BASE + stem + ".zip"
    path = cache / (stem + ".zip")
    if not path.exists():
        with urlopen(url, timeout=60) as response:
            path.write_bytes(response.read())
    data = path.read_bytes()
    manifest[stem] = {"url": url, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
    with ZipFile(BytesIO(data)) as zipped, zipped.open(stem + ".csv") as stream:
        yield from csv.DictReader(TextIOWrapper(stream, encoding="utf-8-sig", newline=""))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=ROOT / ".cache")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    manifest, annual, identity, records = {}, {}, {}, []
    independent = Counter()
    for year in YEARS:
        for r in source_rows("daily", year, args.cache, manifest):
            if r["State Code"] != "48":
                continue
            county = r["county Name"]
            fips = r["State Code"] + r["County Code"]
            day = date.fromisoformat(r["Date"])
            aqi = int(r["AQI"])
            pollutant = r["Defining Parameter"].strip()
            if (day.year != year or len(fips) != 5 or not fips.isdecimal()
                    or identity.setdefault(fips, county) != county or not pollutant):
                raise ValueError(f"Invalid date, geography or pollutant: {r}")
            independent[(county, year, "observed")] += 1
            independent[(county, year, "above_100")] += aqi > 100
            records.append((fips, county, day.isoformat(), year, aqi, pollutant))
        for r in source_rows("annual", year, args.cache, manifest):
            if r["State"] == "Texas":
                key = (r["County"], int(r["Year"]))
                if key in annual or key[1] != year:
                    raise ValueError(f"Unexpected annual row: {r}")
                annual[key] = (int(r["Days with AQI"]), sum(int(r[k]) for k in ANNUAL_HIGH))

    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE years (year INTEGER PRIMARY KEY, days INTEGER NOT NULL)")
        db.executemany("INSERT INTO years VALUES (?,?)", [(y, 365 + calendar.isleap(y)) for y in YEARS])
        db.executescript((ROOT / "sql/coverage.sql").read_text(encoding="utf-8"))
        db.executemany("INSERT INTO daily VALUES (?,?,?,?,?,?)", records)
        panel = pd.read_sql_query("SELECT * FROM county_year ORDER BY fips, year", db)
        drivers = pd.read_sql_query(
            "SELECT fips, year, pollutant, COUNT(*) AS days FROM daily WHERE aqi > 100 "
            "GROUP BY fips, year, pollutant ORDER BY fips, year, pollutant", db)
    metrics = panel.loc[panel.observed.gt(0), ["county", "year", "observed", "above_100"]]
    measured = {(r.county, r.year): (r.observed, r.above_100) for r in metrics.itertuples()}
    if measured != annual:
        raise ValueError(f"Daily/annual differences: {(measured.items() ^ annual.items())}")
    for (county, year), counts in measured.items():
        if counts != tuple(independent[(county, year, x)] for x in ("observed", "above_100")):
            raise ValueError("SQLite and Python count mismatch")
    if drivers.days.sum() != panel.above_100.sum():
        raise ValueError("Defining pollutant totals do not reconcile")

    cohort_rows = []
    cohort_ids = {}
    for threshold in (.75, .90, .95, 1.0):
        eligible = panel.groupby("fips").coverage.min()
        cohort_ids[threshold] = eligible[eligible.ge(threshold)].index
        group = panel[panel.fips.isin(cohort_ids[threshold])]
        for year, rows in group.groupby("year"):
            observed, high = rows[["observed", "above_100"]].sum()
            possible = rows["days"].sum()
            cohort_rows.append({"minimum_coverage": threshold, "year": year, "counties": len(rows),
                                "observed": observed, "above_100": high,
                                "per_100_observed": 100 * high / observed,
                                "missing_days": possible - observed,
                                "lower_calendar_pct": 100 * high / possible,
                                "upper_calendar_pct": 100 * (high + possible - observed) / possible})
    summary = pd.DataFrame(cohort_rows)
    panel["matched_90"] = panel.fips.isin(cohort_ids[.90])
    drivers["matched_90"] = drivers.fips.isin(cohort_ids[.90])
    panel.to_csv(out / "county_year.csv", index=False, float_format="%.8f")
    drivers.to_csv(out / "defining_pollutants.csv", index=False)
    summary.to_csv(out / "coverage_sensitivity.csv", index=False, float_format="%.8f")
    (out / "source_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"{len(records):,} records, {len(identity)} counties, {len(measured)} reconciled county-years")
    print(summary.to_string(index=False))
    print(drivers.loc[drivers.matched_90].groupby(["year", "pollutant"]).days.sum())

    matched = panel.loc[panel.matched_90]
    last = matched.loc[matched.year.eq(2025)].nlargest(10, "per_100_observed").sort_values("per_100_observed")
    baseline = matched.loc[matched.year.eq(2023)].set_index("fips").loc[last.fips]
    fig, (left, right) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [1, 1.25]})
    for cutoff, rows in summary.groupby("minimum_coverage"):
        left.plot(rows.year, rows.per_100_observed, marker="o", lw=2,
                  label=f"≥{cutoff:.0%} · {rows.counties.iloc[0]} counties")
    left.set(title="A. Fixed cohorts by coverage threshold", xticks=YEARS,
             ylabel="Days with AQI >100 per 100 observed days")
    left.legend(frameon=False, fontsize=9)
    right.hlines(last.county, baseline.per_100_observed, last.per_100_observed, color="#b5c0c9", lw=2)
    right.scatter(baseline.per_100_observed, last.county, label="2023", color="#196693", zorder=3)
    right.scatter(last.per_100_observed, last.county, label="2025", color="#bc5100", zorder=3)
    right.set(title="B. Ten highest 2025 rates in the ≥90% cohort",
              xlabel="Days with AQI >100 per 100 observed days")
    right.legend(frameon=False, loc="lower right")
    for ax in (left, right):
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Texas air quality, 2023–2025", fontsize=17, fontweight="bold")
    fig.text(.02, .02, "Source: EPA AirData. Cohorts meet the threshold in every year. Rates describe monitored county-days.", fontsize=9)
    fig.tight_layout(rect=(0, .06, 1, .94))
    fig.savefig(out / "texas_aqi_coverage.png", dpi=175)


if __name__ == "__main__":
    main()
