"""Loading, filtering, and presentation calculations for the UAC dashboard."""
from pathlib import Path

import numpy as np
import pandas as pd

from uac_analytics.analysis import extract_strain_periods, summarize_periods

DATA_PATH = Path(__file__).resolve().parents[1] / 'outputs/uac_analysis/processed_uac_data.csv'
BOOLEAN_COLUMNS = ['is_reported', 'transfer_review_flag', 'discharge_review_flag',
                   'backlog_indicator', 'high_load', 'sustained_pressure']
STOCKS = {'System load': 'total_system_load', 'CBP custody': 'cbp_custody', 'HHS care': 'hhs_care'}
FLOWS = {'Apprehensions': 'apprehended', 'Transfers to HHS': 'transferred',
         'Discharges': 'discharged', 'Net HHS intake': 'net_intake'}


def load_daily(path=DATA_PATH):
    frame = pd.read_csv(path, parse_dates=['date'], dtype={c: 'boolean' for c in BOOLEAN_COLUMNS})
    required = set(STOCKS.values()) | set(FLOWS.values()) | set(BOOLEAN_COLUMNS) | {
        'date', 'rolling_7', 'rolling_14', 'volatility_index', 'backlog_accumulation_rate',
        'observations_7d', 'observations_14d', 'pressure_level', 'high_load_days_14d',
        'net_intake_7d_reported_sum', 'growth_rate', 'discharge_offset_ratio',
    }
    if missing := required.difference(frame.columns):
        raise ValueError(f'Updated notebook columns are missing: {sorted(missing)}')
    frame = frame.sort_values('date').reset_index(drop=True)
    if frame.empty or frame['date'].isna().any() or frame['date'].duplicated().any():
        raise ValueError('The export must contain valid, unique dates.')
    if not frame['date'].diff().dropna().eq(pd.Timedelta(days=1)).all():
        raise ValueError('The export must contain the complete daily index, including unreported dates.')
    if frame['is_reported'].isna().any():
        raise ValueError('Every date must have a reporting indicator.')
    raw_columns = ['apprehended', 'cbp_custody', 'transferred', 'hhs_care', 'discharged']
    reported = frame['is_reported']
    if frame.loc[reported, raw_columns].isna().any().any():
        raise ValueError('Reported dates contain missing raw counts. Re-run notebook validation.')
    if frame.loc[~reported, raw_columns].notna().any().any():
        raise ValueError('Unreported dates must preserve missing raw counts.')
    if not np.allclose(frame.loc[reported, 'total_system_load'],
                       frame.loc[reported, 'cbp_custody'] + frame.loc[reported, 'hhs_care']):
        raise ValueError('System load does not match its component counts.')
    return frame


def select_dates(frame, start, end):
    return frame.loc[frame['date'].between(pd.Timestamp(start), pd.Timestamp(end))].copy()


def view_table(selected, granularity):
    if granularity == 'Daily':
        result = selected.copy()
        result['cumulative_reported_net_in_selection'] = result['net_intake'].cumsum()
        return result
    result = summarize_periods(selected, {'Weekly': 'W-SUN', 'Monthly': 'M'}[granularity])
    result['cumulative_reported_net_in_selection'] = result['net_intake_reported_sum'].cumsum()
    return result


def kpis(selected):
    observed = selected.loc[selected['is_reported']]
    latest = observed.iloc[-1] if not observed.empty else None
    transfers = observed['transferred'].sum(min_count=1)
    discharges = observed['discharged'].sum(min_count=1)
    # Rolling cards refer to the selected end date, not the last reported stock date.
    end = selected.iloc[-1]
    return {
        'latest': latest,
        'reported': len(observed), 'days': len(selected),
        'coverage': 100 * len(observed) / len(selected),
        'net': observed['net_intake'].sum(min_count=1),
        'offset': 100 * discharges / transfers if pd.notna(transfers) and transfers > 0 else np.nan,
        'volatility': end['volatility_index'],
        'backlog_rate': end['backlog_accumulation_rate'],
        'end': end,
    }


def overlapping_strain_periods(frame, start, end):
    """Keep original episode evidence; add the intersection with the chosen range."""
    periods = extract_strain_periods(frame)
    if periods.empty:
        return periods.assign(visible_start=pd.Series(dtype='datetime64[ns]'),
                              visible_end=pd.Series(dtype='datetime64[ns]'),
                              qualifying_days_in_selection=pd.Series(dtype='int64'))
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    result = periods.loc[(periods['qualifying_start'] <= end) & (periods['qualifying_end'] >= start)].copy()
    result['visible_start'] = result['qualifying_start'].clip(lower=start)
    result['visible_end'] = result['qualifying_end'].clip(upper=end)
    result['qualifying_days_in_selection'] = (result['visible_end'] - result['visible_start']).dt.days + 1
    return result
