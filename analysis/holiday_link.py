"""Do holiday periods move subway reliability? Links TransitPulse (monthly, weekday) to Holiday Demand (daily).

Inputs
  data/analysis/monthly_system.csv                 TransitPulse system-wide monthly reliability (weekday trips)
  $HOLIDAY_DATA (default ../nyc-holidaypulse/data) Holiday Demand daily station entries + holiday calendar
Resolution caveat: reliability is monthly and weekday-only, holidays are days, so this can only detect
month-level association. It cannot say that a particular holiday day was less reliable.
"""
from __future__ import annotations

import os
from pathlib import Path

import duckdb
import matplotlib
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
HOL = Path(os.environ.get("HOLIDAY_DATA", ROOT.parent / "nyc-holidaypulse" / "data"))
OUT = ROOT / "analysis"

con = duckdb.connect()
cal = con.execute(f"""
    SELECT CAST(target_date AS DATE) AS d, is_weekend,
           (within_7d_thanksgiving OR within_7d_christmas OR within_7d_new_year) AS in_window
    FROM '{(HOL / "features/calendar_features.parquet").as_posix()}'
    WHERE target_date BETWEEN DATE '2022-01-01' AND DATE '2025-12-31'""").df()
cal["d"] = pd.to_datetime(cal["d"])
cal["month"] = cal["d"].dt.to_period("M").dt.to_timestamp()
cal["weekday_window"] = (~cal["is_weekend"].astype(bool)) & cal["in_window"].astype(bool)
m = cal.groupby("month").agg(weekday_window_days=("weekday_window", "sum")).reset_index()

sysm = pd.read_csv(ROOT / "data/analysis/monthly_system.csv", parse_dates=["month"])
df = sysm.merge(m, on="month")
df["year"] = df["month"].dt.year.astype(str)
df["moy"] = df["month"].dt.month

# Daily ridership: how deep is the holiday dip? (system-wide estimated entries, weekdays only)
daily = con.execute(f"""
    SELECT CAST(service_date AS DATE) AS d, SUM(estimated_entries) AS entries
    FROM '{(HOL / "processed/mta_station_daily.parquet").as_posix()}'
    WHERE service_date BETWEEN DATE '2022-01-01' AND DATE '2025-12-31' GROUP BY 1""").df()
daily["d"] = pd.to_datetime(daily["d"])
daily = daily.merge(cal[["d", "is_weekend", "in_window"]], on="d")
daily = daily[~daily["is_weekend"].astype(bool)].copy()
daily["year"] = daily["d"].dt.year
base = daily[~daily["in_window"].astype(bool)].groupby(["year", daily["d"].dt.month])["entries"].median()
daily["base"] = [base.get((y, mo), np.nan) for y, mo in zip(daily["year"], daily["d"].dt.month)]
win = daily[daily["in_window"].astype(bool)].dropna(subset=["base"])
dip = float((win["entries"] / win["base"] - 1).median() * 100) if len(win) else float("nan")

rows = []
for y, label in [("cjt_percent", "Passenger-weighted CJTP (points)"),
                 ("ajt_minutes_per_trip", "Additional journey time (minutes per trip)"),
                 ("passenger_trips", "Weekday passenger trips (millions)")]:
    d = df.copy()
    if y == "passenger_trips":
        d[y] = d[y] / 1e6
    # Year and calendar-month fixed effects remove trend and seasonality; what is left is the holiday-window effect.
    fit = smf.ols(f"{y} ~ weekday_window_days + C(year) + C(moy)", data=d).fit(cov_type="HC3")
    b, ci = fit.params["weekday_window_days"], fit.conf_int().loc["weekday_window_days"]
    rows.append((label, b, ci[0], ci[1], fit.pvalues["weekday_window_days"]))
res = pd.DataFrame(rows, columns=["outcome", "per_extra_holiday_window_weekday", "ci_low", "ci_high", "p"])
res.to_csv(OUT / "holiday_link_results.csv", index=False)

fig, ax = plt.subplots(figsize=(7, 4), dpi=150)
d = df.copy()
d["cjt_dev"] = d["cjt_percent"] - d.groupby("year")["cjt_percent"].transform("mean")
ax.scatter(d["weekday_window_days"], d["cjt_dev"], s=26, color="#2563EB")
ax.axhline(0, color="#9CA3AF", lw=0.8)
ax.set_xlabel("Weekdays in a holiday window that month")
ax.set_ylabel("CJTP minus that year's average (points)")
ax.set_title("Holiday weeks and subway reliability, 48 months", fontsize=10)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(ROOT / "dashboards/screenshots/holiday_link.png")

fmtp = lambda p: "<0.001" if p < 0.001 else f"{p:.3f}"
md = ["# Do holidays move subway reliability?", "",
      "Links TransitPulse reliability (monthly, weekdays) with the Holiday Demand calendar and daily ridership. Window: Jan 2022 to Dec 2025, 48 months. A **holiday window** is any weekday within 7 days of Thanksgiving, Christmas or New Year.", "",
      f"**Ridership dip.** Median weekday system-wide entries inside a holiday window are **{dip:+.1f}%** versus non-window weekdays in the same month and year (estimated station entries from Holiday Demand).", "",
      "**Reliability.** OLS with year and calendar-month fixed effects (HC3 intervals), outcome per additional holiday-window weekday in a month:", "",
      "| Outcome | Effect | 95% CI | p |", "|---|---:|---|---:|"]
md += [f"| {r.outcome} | {r.per_extra_holiday_window_weekday:+.3f} | {r.ci_low:+.3f} to {r.ci_high:+.3f} | {fmtp(r.p)} |" for r in res.itertuples()]
md += ["", "![Holiday-window weekdays vs reliability](../dashboards/screenshots/holiday_link.png)", "",
       "**Limits.** Reliability is published monthly for weekdays only, so this tests month-level association, not any holiday day. Holiday windows cluster in Nov, Dec and Jan, so with only four of each month the fixed effects leave few degrees of freedom. A null result here means this data cannot detect an effect, not that none exists. Reproduce with `python analysis/holiday_link.py` (set `HOLIDAY_DATA` if the Holiday Demand repository is elsewhere).", ""]
(ROOT / "docs/HOLIDAY_LINK.md").write_text("\n".join(md), encoding="utf-8")
print("\n".join(md[:14]))
