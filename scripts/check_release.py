"""Validate required release artifacts and the documented fixed source snapshot."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from uac_analytics.dashboard_data import load_daily


def main():
    required = [
        'streamlit_app.py', 'requirements.txt', 'requirements-dev.txt',
        'notebooks/uac_care_load_analysis.ipynb', 'reports/research_paper.md',
        'reports/executive_summary.md', 'reports/figures/care_load_and_strain.png',
        'reports/figures/reported_flows_and_coverage.png', 'docs/deployment.md',
        'docs/data_dictionary.md', '.github/workflows/ci.yml', 'data/source_metadata.json',
    ]
    for name in required:
        if not (ROOT / name).is_file():
            raise SystemExit(f'Missing release artifact: {name}')
    metadata = json.loads((ROOT / 'data/source_metadata.json').read_text(encoding='utf-8'))
    content = (ROOT / metadata['repository_path']).read_bytes().replace(b'\r\n', b'\n')
    assert hashlib.sha256(content).hexdigest() == metadata['normalized_sha256'], 'Source checksum changed; review provenance.'
    daily = load_daily()
    assert len(daily) == metadata['calendar_days']
    assert int(daily['is_reported'].sum()) == metadata['reported_dates']
    assert daily['date'].min().strftime('%Y-%m-%d') == metadata['date_range'][0]
    assert daily['date'].max().strftime('%Y-%m-%d') == metadata['date_range'][1]
    assert daily['total_system_load'].max() == 11762, 'Update the reports for a new source snapshot.'
    assert daily['net_intake'].sum() == -32212, 'Update the reports for a new source snapshot.'
    print(f'Release validation passed: {len(required)} artifacts and documented source snapshot verified.')


if __name__ == '__main__':
    main()
