# Data dictionary and interpretation

## Source fields

The canonical CSV preserves the supplied field names and records. The pipeline maps them to:

| Analysis field | Source meaning | Type and aggregation |
|---|---|---|
| `date` | Reporting date | Calendar date |
| `apprehended` | Children apprehended and placed in CBP custody | Nonnegative count; reported flow sum |
| `cbp_custody` | Children in CBP custody | Snapshot; reported-day mean |
| `transferred` | Children transferred out of CBP custody | Reported flow; treated as HHS inflow proxy |
| `hhs_care` | Children in HHS care | Snapshot; reported-day mean |
| `discharged` | Children discharged from HHS care | Reported flow sum; destination not independently verified |

Counts do not measure unique children across days. No facility identifiers, bed capacity, staffing, clinical acuity, or individual-level attributes are available.

## Daily derived fields

| Field | Definition |
|---|---|
| `is_reported` | True for a date with a source record; false for inserted calendar dates |
| `transfer_review_flag` | Transfers exceed CBP snapshot; review indicator, not a confirmed error |
| `discharge_review_flag` | Discharges exceed HHS snapshot; review indicator, not a confirmed error |
| `total_system_load` | CBP custody + HHS care |
| `net_intake` | Transfers − discharges |
| `growth_rate` | Percentage change from the immediately preceding calendar day; unknown if either day is unreported or prior load is zero |
| `cumulative_reported_net_intake` | Cumulative sum of observed daily net intake from dataset start; missing dates remain unknown |
| `rolling_7`, `rolling_14` | Mean reported load in trailing 7/14 calendar days, requiring 4/8 reports |
| `observations_7d`, `observations_14d` | Report counts in those rolling windows |
| `coverage_7d_pct`, `coverage_14d_pct` | Report counts / nominal 7 or 14 days × 100; initial windows include unavailable pre-dataset days in the denominator |
| `net_intake_7d_reported_sum` | Sum of observed net intake within 7 calendar days, requiring 4 reports |
| `backlog_indicator` | Whether that available seven-day sum is positive; unknown when insufficient observations |
| `backlog_accumulation_rate` | Seven-day mean reported net intake, in children per reported day; not an actual backlog count |
| `discharge_offset_ratio` | Discharges / transfers × 100; undefined for zero transfers |
| `volatility_index` | Trailing 14-day sample standard deviation / rolling mean × 100, requiring 8 reports |
| `pressure_level` | Lower (< P50), Moderate (P50 to < P75), Elevated (P75 to < P90), High (≥ P90), or Unreported |
| `high_load` | Elevated or High; unknown on an unreported date |
| `high_load_days_14d` | Observed elevated/high days in a trailing 14-day window, requiring 8 reports |
| `sustained_pressure` | Window has at least 8 elevated/high reported days; unknown when reporting is insufficient |
| Calendar features | `year`, `month`, `day`, `day_of_week`, `quarter` |

Pressure quantiles use the complete fixed historical dataset and remain unchanged by dashboard filters. Rolling summaries can exist on unreported days; they do not estimate that day's load.

## Period and episode outputs

Weekly periods are Monday–Sunday. Monthly and yearly periods follow the calendar. Stocks use reported-day means; flows use sums with `min_count=1`, preserving unknown values when no reports exist. Offset ratios use summed flows, not averaged daily ratios. The dashboard's `cumulative_reported_net_in_selection` resets the observed balance to the selected date range.

`coverage_in_range_pct` divides reported days by calendar days inside the dataset or selection. `coverage_full_period_pct` divides by every calendar day in the period. `partial_period` identifies clipped calendar boundaries; it does not mean the same thing as incomplete reporting.

Strain rows contain full qualifying start/end dates, qualifying-window duration, the earlier evidence start, evidence coverage, reported peak and its date, observed net flow balance, and the reason the run ended. The evidence can extend 13 days before the first qualifying endpoint and can overlap another episode's evidence. Do not sum overlapping episode evidence. A run ends when its rule fails or reporting is insufficient; neither proves operational relief.
