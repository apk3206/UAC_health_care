"""Reproducible data pipeline extracted from the reviewed notebook methodology."""
from pathlib import Path
import numpy as np
import pandas as pd
from uac_analytics.analysis import extract_strain_periods, summarize_periods


def build_tables(source: Path) -> dict[str, pd.DataFrame]:
    """Validate the supplied daily CSV and produce all ten analysis tables."""
    raw = pd.read_csv(source)
    empty_rows = raw.isna().all(axis=1)
    df = raw.loc[~empty_rows].copy()
    df.columns = df.columns.str.strip().str.rstrip('*').str.strip()
    df = df.rename(columns={
        'Date': 'date',
        'Children apprehended and placed in CBP custody': 'apprehended',
        'Children in CBP custody': 'cbp_custody',
        'Children transferred out of CBP custody': 'transferred',
        'Children in HHS Care': 'hhs_care',
        'Children discharged from HHS Care': 'discharged',
    })
    numeric_columns = ['apprehended', 'cbp_custody', 'transferred', 'hhs_care', 'discharged']
    df['date'] = pd.to_datetime(df['date'], format='%B %d, %Y', errors='coerce')
    if df['date'].isna().any():
        raise ValueError('Nonempty records have invalid dates; inspect raw before proceeding.')
    for col in numeric_columns:
        values = pd.to_numeric(df[col].astype(str).str.replace(',', '', regex=False).str.strip(), errors='coerce')
        if values.isna().any() or (~np.isfinite(values)).any() or (values < 0).any() or (values % 1 != 0).any():
            raise ValueError(f'Invalid, missing, negative, or noninteger values in {col}; review source.')
        df[col] = values.astype('Int64')
    if df['date'].duplicated().any():
        raise ValueError('Duplicate dates require source review before reindexing.')
    df = df.sort_values('date').reset_index(drop=True)
    df['transfer_review_flag'] = df['transferred'] > df['cbp_custody']
    df['discharge_review_flag'] = df['discharged'] > df['hhs_care']
    review_flags = df.loc[df['transfer_review_flag'] | df['discharge_review_flag']].copy()
    complete_dates = pd.date_range(df['date'].min(), df['date'].max(), freq='D')
    missing_dates = complete_dates.difference(df['date'])
    missing_df = pd.DataFrame({'date': missing_dates})
    missing_df['day'] = missing_df['date'].dt.day_name()
    df['is_reported'] = True
    df = df.set_index('date').reindex(complete_dates).rename_axis('date').reset_index()
    df['is_reported'] = df['is_reported'].eq(True)
    quality_summary = pd.DataFrame({
        'metric': ['Raw rows', 'Empty rows removed', 'Reported days', 'Calendar days in range',
                   'Unreported days', 'Coverage percent', 'Transfer review flags', 'Discharge review flags'],
        'value': [len(raw), int(empty_rows.sum()), int(df['is_reported'].sum()), len(df),
                  len(missing_dates), 100 * df['is_reported'].mean(),
                  int(df['transfer_review_flag'].sum()), int(df['discharge_review_flag'].sum())]
    })
    df['total_system_load'] = df['cbp_custody'] + df['hhs_care']
    df['net_intake'] = df['transferred'] - df['discharged']
    df['growth_rate'] = (df['total_system_load'].pct_change(fill_method=None) * 100).replace([np.inf, -np.inf], np.nan)
    df['cumulative_reported_net_intake'] = df['net_intake'].cumsum()
    for window, minimum in [(7, 4), (14, 8)]:
        df[f'observations_{window}d'] = df['total_system_load'].rolling(window, min_periods=1).count().astype(int)
        df[f'coverage_{window}d_pct'] = 100 * df[f'observations_{window}d'] / window
        df[f'rolling_{window}'] = df['total_system_load'].rolling(window, min_periods=minimum).mean()
    df['net_intake_7d_reported_sum'] = df['net_intake'].rolling(7, min_periods=4).sum()
    df['backlog_accumulation_rate'] = df['net_intake'].rolling(7, min_periods=4).mean()
    df['backlog_indicator'] = df['net_intake_7d_reported_sum'].gt(0).astype('boolean')
    df.loc[df['net_intake_7d_reported_sum'].isna(), 'backlog_indicator'] = pd.NA
    df['discharge_offset_ratio'] = 100 * df['discharged'] / df['transferred'].replace(0, np.nan)
    df['volatility_index'] = 100 * df['total_system_load'].rolling(14, min_periods=8).std() / df['rolling_14'].replace(0, np.nan)
    df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.month
    df['day'] = df['date'].dt.day
    df['day_of_week'] = df['date'].dt.day_name()
    df['quarter'] = df['date'].dt.quarter
    p50, p75, p90 = df['total_system_load'].dropna().quantile([.5, .75, .9])
    def classify_pressure(load):
        if pd.isna(load): return 'Unreported'
        if load >= p90: return 'High'
        if load >= p75: return 'Elevated'
        if load >= p50: return 'Moderate'
        return 'Lower'
    df['pressure_level'] = df['total_system_load'].apply(classify_pressure)
    df['high_load'] = df['pressure_level'].isin(['Elevated', 'High']).astype('boolean')
    df.loc[~df['is_reported'], 'high_load'] = pd.NA
    df['high_load_days_14d'] = df['high_load'].astype('Float64').rolling(14, min_periods=8).sum()
    df['sustained_pressure'] = df['high_load_days_14d'].ge(8).astype('boolean')
    df.loc[df['high_load_days_14d'].isna(), 'sustained_pressure'] = pd.NA
    pressure_summary = df.groupby('pressure_level').agg(
        days=('date', 'size'), average_load=('total_system_load', 'mean'),
        peak_load=('total_system_load', 'max'), average_reported_net_intake=('net_intake', 'mean'))
    analysis_columns = numeric_columns + ['total_system_load', 'net_intake', 'growth_rate', 'volatility_index']
    statistics = df[analysis_columns].describe().T
    statistics['variance'] = df[analysis_columns].var()
    statistics['skewness'] = df[analysis_columns].skew()
    statistics['kurtosis'] = df[analysis_columns].kurt()
    return {
        'processed_uac_data': df, 'missing_dates': missing_df, 'quality_summary': quality_summary,
        'review_flags': review_flags, 'weekly_analysis': summarize_periods(df, 'W-SUN'),
        'monthly_analysis': summarize_periods(df, 'M'), 'yearly_analysis': summarize_periods(df, 'Y'),
        'statistical_analysis': statistics.reset_index(names='metric'),
        'pressure_summary': pressure_summary.reset_index(), 'strain_periods': extract_strain_periods(df),
    }
