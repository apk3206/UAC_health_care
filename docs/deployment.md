# Deployment guide

## Target configuration

| Setting | Value |
|---|---|
| GitHub owner | `apk3206` |
| Repository | `UAC_health_care` |
| Visibility requested | Public |
| Release branch | `main` |
| Platform | Streamlit Community Cloud |
| App entry point | `streamlit_app.py` |
| Python | 3.11 |
| Dependency file | `requirements.txt` |
| App configuration | `.streamlit/config.toml` |
| Required secrets | None |
| Data source at runtime | `outputs/uac_analysis/processed_uac_data.csv` |

## Pre-deployment verification

Run from the repository root:

```powershell
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python scripts/build_analysis.py
python scripts/check_release.py
python -m streamlit run streamlit_app.py
```

The app reads paths relative to its project directory. No local Downloads path or external data service is required. GitHub Actions runs the tests, rebuild, and release validation on pushes to `main` and on pull requests.

## Publish to Streamlit Community Cloud

1. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/) with the GitHub account that can administer the repository.
2. Choose **Create app**, select `apk3206/UAC_health_care`, branch `main`, and file `streamlit_app.py`.
3. Open **Advanced settings** and select **Python 3.11**. Leave secrets empty.
4. Choose the app subdomain, deploy, and review the build logs.
5. Check Overview, Intake & backlog, Strain periods, and Data & definitions. Test a partial date range and a range with no reports (13–21 January 2023).
6. Copy the resulting app URL into the README and the company submission. Record the deployed Git commit.

These settings follow Streamlit's [deployment documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), [file organization guidance](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization), and [dependency guidance](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies). The hosted service requires an authenticated account session; a local build does not establish a successful cloud deployment.

## Updates and recovery

For a data update, replace the canonical CSV, rebuild analysis, review changed figures and reports, update the source metadata, and run validation before pushing. Do not replace unknown reporting days with zeros. The release metadata intentionally identifies this fixed assignment snapshot; new snapshots require a deliberate metadata/report update.

Community Cloud watches the configured branch. After pushing, check its build logs and the dashboard export timestamp. Use **Reload analysis** if testing locally after a rebuild. The export timestamp is a file timestamp, not a source reporting date.

If an update fails, revert the failing commit through normal Git history and redeploy. Do not force-push over the release branch. Raw input, transformation code, outputs, and the previous commit make the release reproducible.

## Scope

This deployment serves a historical analytical dashboard. It has no scheduled ingestion, private user accounts, clinical workflow, forecasting service, or live HHS integration. Its intended use is the company-assigned analytical project, not an operational case-management system.
