# UAC Health Care Analytics

**System Capacity & Care Load Analytics for Unaccompanied Children**

A reproducible analysis and Streamlit dashboard for reviewing reported CBP and HHS care loads, intake/discharge balance, reporting coverage, and relative historical strain. Built for the company-assigned analytical project using the supplied 2023–2025 dataset.

**Repository:** [apk3206/UAC_health_care](https://github.com/apk3206/UAC_health_care)

**Deployment target:** Streamlit Community Cloud · `main` · `streamlit_app.py` · Python 3.11

![Reported care load and strain windows](reports/figures/care_load_and_strain.png)

## Capabilities

- Six KPI cards: latest reported system load, reported net intake, discharge offset, rolling load volatility, backlog accumulation-rate proxy, and reporting coverage.
- Date-range selection, metric controls, daily/weekly/monthly views, and CBP/HHS comparisons.
- Coverage-aware summaries, explicit missing-data gaps, and CSV downloads.
- Four dated relative-strain periods with evidence coverage, peaks, and ending reasons.
- A research paper, executive briefing, analytical notebook, reproducible pipeline, and automated validation.

## Key findings

| Measure | Result |
|---|---:|
| Study dates | 12 Jan 2023–21 Dec 2025 |
| Reporting coverage | 720 / 1,075 days (66.98%) |
| Highest reported combined load | 11,762 on 20 Dec 2023 |
| Latest reported combined load | 2,502 on 21 Dec 2025 |
| Sustained relative-strain runs | 4 |

These are historical aggregate observations. The dashboard has no live feed. Relative load thresholds do not establish bed-capacity utilization, care quality, or policy effects.

## Quick start

Use Python 3.11 and run from the repository root:

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or activate on macOS/Linux:

```bash
source .venv/bin/activate
```

Then install the application dependencies and start the dashboard:

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Open the URL printed by Streamlit, normally `http://localhost:8501`. The checked-in analysis tables make the dashboard runnable without executing the notebook first. If activation cannot be used, invoke the virtual environment's Python executable directly.

## Reproduce and validate

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python scripts/build_analysis.py
python scripts/check_release.py
```

The build regenerates ten CSV tables and two report figures from `data/raw/hhs_uac_daily.csv`. To execute the complete notebook and refresh its saved charts and tables:

```bash
python scripts/run_notebook.py
```

Alternatively, open the notebook in a Jupyter-compatible editor using the development environment. Jupyter itself is optional and is not a dashboard dependency. Tests verify raw-to-output parity, aggregation, missing-only ranges, zero denominators, strain boundaries, and Streamlit controls using [AppTest](https://docs.streamlit.io/develop/api-reference/app-testing). GitHub Actions repeats validation on Linux with Python 3.11.

## Project structure

```text
UAC_health_care/
├── streamlit_app.py                   # Dashboard entry point
├── uac_analytics/
│   ├── analysis.py                    # Calendar summaries and strain extraction
│   ├── pipeline.py                    # Cleaning, validation, derived metrics
│   ├── dashboard_data.py              # Dashboard data access and filters
│   └── charts.py                      # Interactive visualizations
├── notebooks/
│   └── uac_care_load_analysis.ipynb    # Executed analytical narrative
├── data/
│   ├── raw/hhs_uac_daily.csv          # Canonical supplied input
│   └── source_metadata.json           # Provenance and checksum
├── outputs/uac_analysis/              # Ten reproducible analytical tables
├── reports/
│   ├── research_paper.md
│   ├── executive_summary.md
│   └── figures/
├── docs/                             # Definitions, deployment, release status
├── scripts/                          # Build, notebook execution, release checks
├── tests/                            # Pipeline and dashboard verification
├── .github/workflows/ci.yml
├── .streamlit/config.toml
├── requirements.txt                  # Pinned direct runtime dependencies
└── requirements-dev.txt              # Additional notebook/report dependencies
```

Original drafts and the unused workbook are preserved locally in `archive/`, which is excluded from Git. The previously published notebook remains available in repository history; the maintained notebook has the professional filename shown above.

## Reports and definitions

- [Research paper](reports/research_paper.md): methods, EDA, figures, results, limitations, and recommendations.
- [Executive summary](reports/executive_summary.md): stakeholder findings and recommended actions.
- [Data dictionary](docs/data_dictionary.md): formulas, coverage rules, and episode interpretation.
- [Source provenance](data/README.md): supplied dataset identity and known limitations.
- [Project status](docs/project_status.md): implemented scope and external acceptance steps.
- [Deployment guide](docs/deployment.md): hosting settings, verification, and recovery.

## Analytical interpretation

Custody and care are snapshots; weekly/monthly charts use their reported-day means. Transfers and discharges are flows; summaries use observed-only sums. Missing dates stay unknown. Period coverage includes both the selected interval and the complete calendar period.

The latest-load KPI uses the last reported date inside the selection. Rolling KPIs retain preceding history and display their report counts. Cumulative reported net intake resets to the selected range and is not actual backlog. Pressure thresholds retain the complete historical baseline, and strain evidence can extend outside the chosen dates.

The project does not claim official HHS affiliation. Source-data attribution is retained; no open-source license or redistribution terms are invented for the company assignment. No personal case-level records or credentials are required by the app.

## Refresh and deployment

For source updates, rebuild outputs, update provenance and reports, run checks, and push the reviewed change. The dashboard's **Reload analysis** button refreshes its cache; it does not retrieve new source data.

For Community Cloud, choose `apk3206/UAC_health_care`, branch `main`, entry point `streamlit_app.py`, and Python 3.11 under Advanced settings. No secrets are needed. Follow the [deployment guide](docs/deployment.md), then record the live app URL after confirming the hosted build. Deployment status is not implied by the presence of these files.
