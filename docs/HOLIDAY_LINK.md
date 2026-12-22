# Do holidays move subway reliability?

Links TransitPulse reliability (monthly, weekdays) with the Holiday Demand calendar and daily ridership. Window: Jan 2022 to Dec 2025, 48 months. A **holiday window** is any weekday within 7 days of Thanksgiving, Christmas or New Year.

**Ridership dip.** Median weekday system-wide entries inside a holiday window are **-12.0%** versus non-window weekdays in the same month and year (estimated station entries from Holiday Demand).

**Reliability.** OLS with year and calendar-month fixed effects (HC3 intervals), outcome per additional holiday-window weekday in a month:

| Outcome | Effect | 95% CI | p |
|---|---:|---|---:|
| Passenger-weighted CJTP (points) | +0.095 | -0.342 to +0.532 | 0.670 |
| Additional journey time (minutes per trip) | -0.022 | -0.083 to +0.040 | 0.487 |
| Weekday passenger trips (millions) | +3.023 | -0.441 to +6.487 | 0.087 |

![Holiday-window weekdays vs reliability](../dashboards/screenshots/holiday_link.png)

**Limits.** Reliability is published monthly for weekdays only, so this tests month-level association, not any holiday day. Holiday windows cluster in Nov, Dec and Jan, so with only four of each month the fixed effects leave few degrees of freedom. A null result here means this data cannot detect an effect, not that none exists. Reproduce with `python analysis/holiday_link.py` (set `HOLIDAY_DATA` if the Holiday Demand repository is elsewhere).
