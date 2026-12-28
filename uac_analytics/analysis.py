"""Analysis functions shared with the reviewed notebook; parity checked against its exports."""

import numpy as np
import pandas as pd

def summarize_periods(frame, frequency):
    records = []
    for period, group in frame.groupby(frame['date'].dt.to_period(frequency)):
        reported = int(group['is_reported'].sum())
        start, end = period.start_time.normalize(), period.end_time.normalize()
        calendar_days = (end - start).days + 1
        transfers = group['transferred'].sum(min_count=1)
        discharges = group['discharged'].sum(min_count=1)
        records.append({
            'period_start': start, 'period_end': end,
            'in_range_start': group['date'].min(), 'in_range_end': group['date'].max(),
            'calendar_days': calendar_days, 'days_in_range': len(group),
            'partial_period': len(group) < calendar_days, 'reported_days': reported,
            'unreported_days_in_range': len(group) - reported,
            'coverage_in_range_pct': 100 * reported / len(group),
            'coverage_full_period_pct': 100 * reported / calendar_days,
            'apprehended_reported_sum': group['apprehended'].sum(min_count=1),
            'transferred_reported_sum': transfers, 'discharged_reported_sum': discharges,
            'net_intake_reported_sum': group['net_intake'].sum(min_count=1),
            'mean_reported_net_intake': group['net_intake'].mean(),
            'cbp_custody_mean': group['cbp_custody'].mean(),
            'hhs_care_mean': group['hhs_care'].mean(),
            'total_system_load_mean': group['total_system_load'].mean(),
            'total_system_load_peak': group['total_system_load'].max(),
            'total_system_load_min': group['total_system_load'].min(),
            'total_system_load_std': group['total_system_load'].std(),
            'discharge_offset_ratio': 100 * discharges / transfers if pd.notna(transfers) and transfers > 0 else np.nan,
        })
    return pd.DataFrame(records)

def extract_strain_periods(frame):
    active = frame['sustained_pressure'].fillna(False).astype(bool)
    runs = active.ne(active.shift(fill_value=False)).cumsum()
    columns = ['period_id', 'qualifying_start', 'qualifying_end', 'qualifying_window_days',
               'evidence_start', 'evidence_end', 'evidence_calendar_days', 'evidence_reported_days',
               'evidence_coverage_pct', 'evidence_elevated_high_days', 'evidence_mean_load',
               'evidence_peak_load', 'evidence_peak_date', 'evidence_reported_net_intake',
               'minimum_window_report_count', 'start_evidence_truncated',
               'continues_at_dataset_end', 'end_reason']
    rows = []
    for _, group in frame.loc[active].groupby(runs[active]):
        start, end = group['date'].iloc[0], group['date'].iloc[-1]
        nominal_start = start - pd.Timedelta(days=13)
        evidence_start = max(frame['date'].min(), nominal_start)
        evidence = frame.loc[frame['date'].between(evidence_start, end)]
        observed = evidence.loc[evidence['is_reported']]
        peak = observed.loc[observed['total_system_load'].idxmax()]
        following = frame.loc[frame['date'].eq(end + pd.Timedelta(days=1)), 'sustained_pressure']
        reason = 'Dataset ends' if following.empty else ('Insufficient reporting' if pd.isna(following.iloc[0]) else 'Rule no longer met')
        rows.append([len(rows) + 1, start, end, len(group), evidence_start, end, len(evidence),
                     len(observed), 100 * len(observed) / len(evidence), int(evidence['high_load'].sum()),
                     observed['total_system_load'].mean(), peak['total_system_load'], peak['date'],
                     observed['net_intake'].sum(min_count=1), int(group['observations_14d'].min()),
                     nominal_start < frame['date'].min(), end == frame['date'].max(), reason])
    return pd.DataFrame(rows, columns=columns)
