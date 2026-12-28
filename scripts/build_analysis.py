"""Rebuild analysis CSVs and publication figures from the supplied source snapshot."""
from pathlib import Path
import argparse
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from uac_analytics.pipeline import build_tables


def build_figures(tables, directory):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    directory.mkdir(parents=True, exist_ok=True)
    daily = tables['processed_uac_data']
    monthly = tables['monthly_analysis']
    periods = tables['strain_periods']
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(daily['date'], daily['total_system_load'].astype(float), color='#087f8c', lw=1, label='Reported daily load')
    ax.plot(monthly['period_start'], monthly['total_system_load_mean'], color='#3966c2', lw=2, label='Monthly reported-day mean')
    for i, row in periods.iterrows():
        ax.axvspan(row['qualifying_start'], row['qualifying_end'], alpha=.13, color='#d88724',
                   label='Qualifying strain windows' if i == 0 else None)
    ax.set(title='Reported care load and relative strain windows', ylabel='Children under care', ylim=(0, None))
    ax.legend(loc='upper right', fontsize=8)
    fig.tight_layout()
    fig.savefig(directory / 'care_load_and_strain.png', dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(11, 6), sharex=True)
    for field, label, color in [('transferred_reported_sum', 'Reported transfers', '#3966c2'),
                                ('discharged_reported_sum', 'Reported discharges', '#087f8c')]:
        axes[0].plot(monthly['period_start'], monthly[field], label=label, color=color)
    axes[0].set(title='Monthly reported flows and reporting coverage', ylabel='Children (observed sum)')
    axes[0].legend(fontsize=8)
    axes[1].bar(monthly['period_start'], monthly['coverage_in_range_pct'], width=20, color='#087f8c')
    axes[1].set(ylabel='In-range coverage (%)', ylim=(0, 100))
    fig.tight_layout()
    fig.savefig(directory / 'reported_flows_and_coverage.png', dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'data/raw/hhs_uac_daily.csv')
    parser.add_argument('--output', type=Path, default=ROOT / 'outputs/uac_analysis')
    parser.add_argument('--skip-figures', action='store_true')
    args = parser.parse_args()
    tables = build_tables(args.source)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(args.output / f'{name}.csv', index=False, lineterminator='\n')
    if not args.skip_figures:
        build_figures(tables, ROOT / 'reports/figures')
    print(f'Built {len(tables)} tables; {len(tables["processed_uac_data"]):,} daily index rows.')


if __name__ == '__main__':
    main()
