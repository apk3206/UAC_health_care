# System Capacity and Care Load Analytics for Unaccompanied Children

**Project:** UAC Health Care Analytics

**Study period:** 12 January 2023–21 December 2025

**Analysis type:** Retrospective descriptive analysis of a supplied aggregate dataset

**Release:** 1.0.0

## Abstract

This project develops a reproducible framework for examining reported care load and flows across U.S. Customs and Border Protection (CBP) custody and Department of Health and Human Services (HHS) care. The supplied dataset contains 720 reported dates across 1,075 calendar days, giving 66.98% reporting coverage. Following removal of 450 empty rows, a complete daily index preserves 355 unreported dates without imputation. The analysis combines load snapshots, observed transfer/discharge balances, coverage-aware rolling statistics, and relative historical pressure thresholds. Mean reported system load was 8,846.54 children in 2023, 7,319.86 in 2024, and 2,575.74 in 2025. The maximum reported combined load was 11,762 on 20 December 2023. Four sustained relative-pressure runs were identified; the longest contained 142 consecutive qualifying window-end dates. These indicators support retrospective monitoring but do not measure bed utilization, clinical workload, actual backlog, or policy effects. An interactive Streamlit application makes the findings available with explicit reporting coverage and interpretation notes.

## 1. Purpose and scope

The assignment frames unaccompanied-child care as a pipeline involving CBP intake and custody, transfer into HHS care, ongoing support, and discharge. Its analytical objectives are to quantify reported care loads, examine inflow/outflow balance, and identify sustained pressure periods. This study operationalizes those objectives using the six supplied data fields. It does not independently establish the brief's institutional claim that HHS lacks an analytical framework, nor does it evaluate the effectiveness of any specific policy.

The research questions are:

1. How do reported combined and agency-specific care loads vary over time?
2. How do reported transfers and discharges balance across calendar periods?
3. Which historical windows show sustained, relatively high care loads?
4. How does reporting coverage constrain each conclusion?

## 2. Dataset and quality assessment

The source is the assignment-provided CSV, retained as [`data/raw/hhs_uac_daily.csv`](../data/raw/hhs_uac_daily.csv). Its original filename and a normalized content checksum are recorded in [source metadata](../data/source_metadata.json). The exact original download URL and retrieval date were not supplied. An additional local workbook was not used.

The dataset contains reporting date, apprehensions, CBP custody, transfers out of CBP, HHS care, and HHS discharges. Counts are aggregate; individual children cannot be followed across reporting days. Custody and care counts are snapshots, whereas apprehensions, transfers, and discharges are reported flows.

| Quality measure | Result |
|---|---:|
| Raw rows | 1,170 |
| Completely empty rows removed | 450 |
| Unique reported dates | 720 |
| Calendar days in observed range | 1,075 |
| Unreported dates | 355 |
| Reporting coverage | 66.98% |
| Duplicate reporting dates | 0 |
| Negative source counts | 0 |
| Transfer-versus-CBP-snapshot review flags | 86 |
| Discharge-versus-HHS-snapshot review flags | 0 |

Dates are parsed and ordered, comma-separated counts are converted to nullable integers, and invalid dates, negative counts, fractional counts, or duplicate dates stop the build for review. The complete daily index distinguishes absent reports from zero activity. No interpolation, forward fill, or zero imputation is performed.

The 86 transfer flags are retained. A flow can exceed a snapshot because of timing and turnover; the flag alone does not prove an erroneous record. Original reporting definitions and snapshot times would be needed to resolve the flags.

## 3. Methods

### 3.1 Load and flow metrics

Total system load is CBP custody plus HHS care on a reported date. Net HHS intake is transfers minus discharges and is treated as an observed flow-balance proxy. Daily growth is calculated only between adjacent reported calendar days. Cumulative reported net intake sums available observations while leaving missing dates unknown; it is not an estimate of actual accumulated backlog.

Discharge offset equals reported discharges divided by reported transfers, multiplied by 100. A zero denominator yields an undefined value. For weekly, monthly, and yearly summaries, the ratio uses summed flows rather than the mean of daily ratios. Stocks are averaged over reported dates; flows are summed over reported dates with all-missing periods preserved as unknown.

Weeks run Monday–Sunday. Each aggregated row carries full calendar boundaries, its portion inside the analyzed date range, the number of reported dates, and coverage using both denominators. This prevents partial boundary periods from being mistaken for complete calendar periods.

### 3.2 Rolling pressure and volatility

Seven- and 14-calendar-day rolling load means require at least four and eight reports, respectively. Observation counts accompany the statistics. The volatility index is the 14-day sample standard deviation divided by its mean, expressed as a percentage. The backlog-pressure indicator is a positive seven-day reported net-intake sum, with at least four reports. The accumulation-rate proxy is mean reported net intake within that window, in children per reported day.

These statistics can be available at an unreported endpoint because earlier reports contribute to the window. They do not reconstruct that day's missing load. Their partial-window nature must be considered when comparing periods with different reporting coverage.

### 3.3 Relative historical strain

Reported system load is classified against full-history percentiles: P50 = 6,633.5, P75 = 8,249.5, and P90 = 9,920.9. Values below P50 are Lower; P50–<P75 Moderate; P75–<P90 Elevated; and values at least P90 High. These are historical distribution thresholds, not operational capacity limits.

A trailing 14-day window qualifies as sustained relative pressure when at least eight reported dates are Elevated or High and at least eight reports are available. A strain period is a contiguous run of qualifying window-end dates. Its evidence span begins up to 13 days before the first qualifying date. Insufficient reporting breaks a run. Neither a broken run nor a nonqualifying window demonstrates that clinical or staffing strain has ended.

Thresholds are fixed for this retrospective dataset and do not change with dashboard date filters. A prospective alert system would instead require a predetermined baseline, evaluation on later observations, and operational capacity evidence.

## 4. Results

### 4.1 Temporal patterns in reported load

| Year | Reported dates | In-range coverage | Mean reported system load | Peak reported load |
|---|---:|---:|---:|---:|
| 2023 | 230 | 64.97% | 8,846.54 | 11,762 |
| 2024 | 251 | 68.58% | 7,319.86 | 10,994 |
| 2025 | 239 | 67.32% | 2,575.74 | 6,471 |

The highest observed combined load occurred on 20 December 2023, comprising 246 children in CBP custody and 11,516 in HHS care. The last report, 21 December 2025, recorded a combined 2,502 children. The annual reported-day means indicate markedly lower observed loads in 2025. This is a descriptive comparison: 2023 and 2025 are partial years, coverage differs, and no causal attribution is supported.

![Reported care load and relative strain windows](figures/care_load_and_strain.png)

*Figure 1. Daily report gaps are preserved. Monthly values are reported-day means. Shading identifies qualifying rolling-window endpoints, not uninterrupted observed high-load days.*

### 4.2 Observed transfer and discharge balance

| Year | Reported transfers | Reported discharges | Reported net intake | Discharge offset |
|---|---:|---:|---:|---:|
| 2023 | 36,124 | 66,244 | −30,120 | 183.38% |
| 2024 | 52,552 | 51,689 | +863 | 98.36% |
| 2025 | 3,965 | 6,920 | −2,955 | 174.53% |

Reported discharges exceeded reported transfers in 2023 and 2025; the observed balance was slightly positive in 2024. These are incomplete-calendar flow totals, not annual throughput estimates. Cumulative reported net intake across all records is −32,212, whereas the HHS snapshot changes by −4,082 from the first to last report. The measures do not reconcile: reporting gaps, stock/flow timing, and source definitions prevent reconstructing a complete balance from these fields alone.

![Reported monthly flows and coverage](figures/reported_flows_and_coverage.png)

*Figure 2. Reported flow sums are shown with in-range monthly reporting coverage. Missing flows are not estimated.*

### 4.3 Sustained relative-pressure periods

| Qualifying start | Qualifying end | Window-end dates | Evidence coverage | Evidence peak | Ending reason |
|---|---|---:|---:|---:|---|
| 7 May 2023 | 22 May 2023 | 16 | 72.41% | 9,084 | Rule no longer met |
| 10 August 2023 | 14 August 2023 | 5 | 55.56% | 9,149 | Insufficient reporting |
| 27 August 2023 | 15 January 2024 | 142 | 65.81% | 11,762 | Rule no longer met |
| 31 January 2024 | 25 March 2024 | 55 | 69.12% | 9,327 | Rule no longer met |

The longest run spans late August 2023 to mid-January 2024. Its evidence span contains 102 reports across 155 calendar days, including 101 Elevated/High observations. The five-endpoint August run ends because reporting becomes insufficient, illustrating why absent evidence cannot be interpreted as relief. Evidence spans can overlap; their counts and flow totals must not be summed across runs.

## 5. Dashboard and reproducibility

The Streamlit dashboard provides six KPI cards, date selection, metric controls, daily/weekly/monthly views, agency comparisons, net-intake and cumulative-balance charts, strain-period evidence, and CSV downloads. It identifies the date of the latest available stock snapshot and the reporting counts underlying end-date rolling indicators. The dataset is a fixed historical export, not a live feed.

The package, notebook, and command-line build preserve the same analytical definitions. Tests compare all ten rebuilt tables with saved notebook outputs and exercise date filtering, incomplete reporting, zero denominators, empty strain results, and interactive dashboard controls. Dependencies, a source checksum, release validation, and a GitHub Actions workflow support reproducibility. Cloud deployment success must be verified separately from local testing.

## 6. Limitations

Approximately one-third of dates are unreported. The observation mechanism is not established, so observed means and flow sums need not represent all calendar days. Initial and final partial years limit annual comparability. The data do not disclose staffed beds, facility limits, clinical acuity, service duration, or workforce availability; numerical load cannot be translated directly into care quality or staffing requirements. Transfers out of CBP are an inflow proxy, and discharge destinations are not independently verified.

Percentile rules and minimum-report cutoffs are transparent analytical choices, not validated operational thresholds. Full-history percentiles use information from the entire retrospective period. Correlations are descriptive and partly mechanical because combined load contains its components. No forecast, causal model, uncertainty-adjusted missing-data estimate, or policy-impact evaluation is claimed.

## 7. Recommendations

1. Display reporting coverage beside every load and flow summary; treat insufficient evidence as unknown.
2. Use the identified periods to prioritize retrospective operational review and compare them with staffing, facility, and care-quality records.
3. Obtain staffed-bed capacity and clinical need measures before converting load percentiles into resource-allocation thresholds.
4. Confirm flow intervals and snapshot times with the data provider before interpreting flags or attempting stock-flow reconciliation.
5. For future monitoring, establish a prior baseline, assess threshold sensitivity, validate alert usefulness against operational outcomes, and document refresh responsibilities.

The project supplies a transparent historical monitoring framework. Its strongest supported conclusions concern reported load, observed flow balance, and the availability of evidence; operational capacity and humanitarian outcomes require additional data.

## Sources and reproducibility references

1. Assignment-provided CSV: [`data/raw/hhs_uac_daily.csv`](../data/raw/hhs_uac_daily.csv); [provenance](../data/source_metadata.json).
2. User-provided project brief, *System Capacity & Care Load Analytics for Unaccompanied Children*. Used to define objectives; institutional assertions were not independently verified.
3. [Analysis notebook](../notebooks/uac_care_load_analysis.ipynb), [derived tables](../outputs/uac_analysis/), and [metric dictionary](../docs/data_dictionary.md).
4. Streamlit: [application testing](https://docs.streamlit.io/develop/api-reference/app-testing) and [Community Cloud deployment](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), consulted for implementation and hosting procedures.
