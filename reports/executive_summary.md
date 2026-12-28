# Executive summary

**System Capacity and Care Load Analytics for Unaccompanied Children**

**Audience:** Government program and care-system stakeholders

**Period assessed:** 12 January 2023–21 December 2025

## Decision relevance

This project provides a reproducible view of reported CBP and HHS care loads, observed transfer/discharge balance, and sustained periods of relatively high load. An interactive dashboard supports date selection, agency comparison, weekly/monthly planning views, reporting-quality review, and downloadable evidence.

## Principal findings

- **720 dates were reported across 1,075 calendar days: 66.98% coverage.** Missing dates remain unknown throughout the analysis.
- **Reported combined load peaked at 11,762 children on 20 December 2023.** The final report, 21 December 2025, recorded 2,502 children.
- **Mean reported load declined across the three calendar years:** 8,846.54 in 2023, 7,319.86 in 2024, and 2,575.74 in 2025. These are reported-day averages; the boundary years are partial and coverage differs.
- **Four sustained relative-pressure runs were identified.** The longest covers 27 August 2023–15 January 2024, with 142 qualifying rolling-window endpoints. This does not mean 142 continuously observed high-load days.
- **Reported flow balance differs from actual backlog.** Cumulative reported transfers minus discharges equals −32,212, while HHS care changes by −4,082 between the first and last snapshots. Missing flows and reporting definitions prevent a full reconciliation.

## Recommended actions

1. **Use the dashboard for situational review.** Compare load with reporting coverage and inspect dated strain periods before prioritizing operational follow-up.
2. **Add the information needed for capacity decisions.** Staffed beds, facility limits, staffing rosters, and clinical need measures are necessary to translate counts into resource requirements.
3. **Clarify reporting definitions.** Confirm custody snapshot times, transfer/discharge intervals, and the reasons for absent reports. The 86 transfer-versus-custody flags are review prompts, not established errors.
4. **Formalize future monitoring.** Assign data-refresh ownership and validate prospective alert thresholds against operational experience before using them for staffing or funding decisions.

## Interpretation boundaries

Pressure levels compare each report with the historical distribution; they do not establish overcrowding, safe capacity, or clinical service quality. A missing report or a nonqualifying strain window does not demonstrate relief. Discharges are not independently verified sponsor placements. The study supports descriptive monitoring and does not attribute changes to policy or forecast future demand.

## Delivered capability

The submission includes a validated analysis notebook, reusable Python pipeline, ten analytical tables, a Streamlit dashboard with six KPI cards and date/metric controls, automated checks, a research report, and deployment documentation. The hosting target is Streamlit Community Cloud with GitHub as the release source. A live URL and hosted build result must be recorded after deployment completes.

For detailed evidence, consult the [research paper](research_paper.md), [strain-period table](../outputs/uac_analysis/strain_periods.csv), and [data dictionary](../docs/data_dictionary.md).
