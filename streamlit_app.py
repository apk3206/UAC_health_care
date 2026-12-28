"""Interactive UAC care-load dashboard. Run: python -m streamlit run streamlit_app.py"""
from datetime import datetime

import pandas as pd
import streamlit as st

from uac_analytics.charts import net_chart, pressure_chart, time_series
from uac_analytics.dashboard_data import DATA_PATH, FLOWS, STOCKS, kpis, load_daily, overlapping_strain_periods, select_dates, view_table

st.set_page_config(page_title='UAC | Care load monitor', page_icon=':material/monitoring:', layout='wide')
st.caption('UAC PROGRAM  /  SYSTEM CAPACITY & CARE LOAD')
st.title('Care load monitor')
st.write('Explore reported care loads, intake pressure, and sustained high-load periods across CBP and HHS.')


@st.cache_data(ttl=300, max_entries=4, show_spinner=False)
def cached_data(path, modified_ns):
    return load_daily(path)


def number(value, decimals=0, suffix=''):
    return '—' if pd.isna(value) else f'{value:,.{decimals}f}{suffix}'


def show_chart(table, x, series, ylabel, key):
    if not series:
        st.info('Select at least one metric in the sidebar to show this chart.')
    elif table[list(series.values())].notna().any().any():
        st.altair_chart(time_series(table, x, series, ylabel), key=key)
    else:
        st.info('No reported values for these metrics in the selected dates.')


try:
    stamp = DATA_PATH.stat().st_mtime_ns
    daily = cached_data(str(DATA_PATH), stamp)
except (OSError, ValueError, KeyError) as error:
    st.error(f'The analysis export could not be loaded: {error}')
    st.info('Run the updated notebook through its export cell to create outputs/uac_analysis/processed_uac_data.csv, then reload this page.')
    st.stop()

first, last = daily['date'].min().date(), daily['date'].max().date()
with st.sidebar:
    st.header('Explore the data')
    date_range = st.date_input('Reporting dates', value=(first, last), min_value=first, max_value=last,
                               key='date_range', format='DD/MM/YYYY')
    granularity = st.segmented_control('Time view', ['Daily', 'Weekly', 'Monthly'], default='Weekly',
                                       required=True, key='granularity')
    st.caption('Weeks run Monday–Sunday. Periods are clipped to your selected dates.')
    st.divider()
    load_metrics = st.multiselect('Care load metrics', list(STOCKS), default=list(STOCKS), key='load_metrics')
    flow_metrics = st.multiselect('Flow metrics', list(FLOWS), default=['Transfers to HHS', 'Discharges'], key='flow_metrics')
    rolling = st.toggle('Show 7- and 14-day load means', value=True, key='rolling', disabled=granularity != 'Daily')
    shade = st.toggle('Highlight strain periods', value=True, key='strain_shading')
    st.divider()
    st.caption(f'Dataset: {first:%d %b %Y} – {last:%d %b %Y}')
    st.caption('Historical analysis • no live data feed')
    if st.button('Reload analysis', icon=':material/refresh:', key='reload'):
        cached_data.clear()
        st.rerun()

if len(date_range) != 2:
    st.info('Select both a start date and an end date to explore the data.')
    st.stop()
start, end = date_range
selected = select_dates(daily, start, end)
if selected.empty:
    st.info('No dates fall within this selection.')
    st.stop()
summary = view_table(selected, granularity)
stats = kpis(selected)
periods = overlapping_strain_periods(daily, start, end)
latest = stats['latest']
st.caption(f'{start:%d %b %Y} – {end:%d %b %Y}  ·  {granularity} view  ·  '
           f'{stats["reported"]:,} of {stats["days"]:,} days reported ({stats["coverage"]:.1f}%)')

with st.container(horizontal=True):
    st.metric('Children under care', number(latest['total_system_load'] if latest is not None else float('nan')),
              border=True, help='Latest reported CBP + HHS snapshot within the selected range; not a sum or unique-child count.')
    st.metric('Net intake pressure', number(stats['net']), border=True,
              help='Sum of reported transfers minus discharges within the selection. Positive means more reported inflow.')
    st.metric('Discharge offset', number(stats['offset'], 1, '%'), border=True,
              help='Selected reported discharges ÷ transfers × 100. Undefined when transfers are zero or unreported.')
with st.container(horizontal=True):
    st.metric('Care load volatility', number(stats['volatility'], 2, '%'), border=True,
              help='At the selected end date: 14-day sample standard deviation ÷ mean load × 100, requiring 8 reports.')
    st.metric('Backlog accumulation rate', number(stats['backlog_rate'], 1), border=True,
              help='At the selected end date: mean reported net intake in a 7-day window, requiring 4 reports; children per reported day. Not an actual backlog count.')
    st.metric('Reporting coverage', number(stats['coverage'], 1, '%'), border=True,
              help='Reported days ÷ calendar days within the selection. Missing days are never counted as zero activity.')

if latest is not None:
    st.caption(f'Care snapshot: {latest["date"]:%d %b %Y}. Flow cards cover the selected range. '
               f'Rolling cards end {end:%d %b %Y}, using {int(stats["end"]["observations_7d"])} / 7 '
               f'and {int(stats["end"]["observations_14d"])} / 14 reports; preceding dates outside the selection may contribute.')
else:
    st.warning('No reports in this selection. Flow and stock values are unknown; rolling context may still use earlier reports.')
if latest is not None and latest['date'].date() < end:
    st.info(f'The selected end date is unreported. The care snapshot shown is from {latest["date"]:%d %b %Y}.')

section = st.segmented_control('Analysis section', ['Overview', 'Intake & backlog', 'Strain periods', 'Data & definitions'],
                               default='Overview', required=True, key='section')
is_daily = granularity == 'Daily'
x = 'date' if is_daily else 'period_start'

if section == 'Overview':
    with st.container(border=True):
        st.subheader('System load overview')
        st.caption('Daily snapshots' if is_daily else 'Mean load across reported days in each selected calendar period')
        series = {label: STOCKS[label] if is_daily else f'{STOCKS[label]}_mean' for label in load_metrics}
        if is_daily and rolling and 'System load' in load_metrics:
            series.update({'7-day load mean': 'rolling_7', '14-day load mean': 'rolling_14'})
        show_chart(summary, x, series, 'Children under care', 'load_chart')
        st.caption('Gaps represent missing reports. Rolling means summarize available reports; they do not fill daily gaps.')
    with st.container(border=True):
        st.subheader('CBP and HHS comparison')
        comparison = {label: STOCKS[label] if is_daily else f'{STOCKS[label]}_mean'
                      for label in load_metrics if label != 'System load'}
        show_chart(summary, x, comparison, 'Children under care', 'comparison_chart')
    with st.container(border=True):
        st.subheader('Reporting coverage')
        if is_daily:
            coverage = selected[['date', 'is_reported']].copy()
            coverage['Reported (%)'] = coverage['is_reported'].astype(int) * 100
            st.bar_chart(coverage, x='date', y='Reported (%)', color='#087f8c', height=160)
        else:
            st.bar_chart(summary.rename(columns={'coverage_in_range_pct': 'Selected-period coverage (%)'}),
                         x='period_start', y='Selected-period coverage (%)', color='#087f8c', height=180)
        st.caption('Coverage uses the selected portion of each period. Full-calendar coverage and partial-period flags are available in Data & definitions.')

elif section == 'Intake & backlog':
    with st.container(border=True):
        st.subheader('Intake, transfers, and discharges')
        st.caption('Available daily flows' if is_daily else 'Sums of reported flows; incomplete periods are not estimated')
        series = {label: FLOWS[label] if is_daily else f'{FLOWS[label]}_reported_sum' for label in flow_metrics}
        show_chart(summary, x, series, 'Reported children', 'flow_chart')
    with st.container(border=True):
        st.subheader('Net HHS intake')
        st.altair_chart(net_chart(summary, x, 'net_intake' if is_daily else 'net_intake_reported_sum'), key='net_chart')
        st.caption('Amber: positive reported inflow imbalance. Teal: negative imbalance. Missing reports do not establish relief.')
    with st.container(border=True):
        st.subheader('Cumulative reported net intake')
        show_chart(summary, x, {'Observed flow balance': 'cumulative_reported_net_in_selection'},
                   'Children, cumulative reported net', 'cumulative_chart')
        st.caption('Starts from the selected range. This observed-only sum is not the actual backlog or the change in HHS custody.')
    with st.container(border=True):
        st.subheader('Backlog pressure context')
        show_chart(selected, 'date', {'7-day mean reported net intake': 'backlog_accumulation_rate'},
                   'Children per reported day', 'backlog_chart')
        st.caption('Always shown at daily resolution: at least 4 reports in 7 calendar days. Windows retain history before the selected start.')

elif section == 'Strain periods':
    thresholds = daily['total_system_load'].quantile([.75, .9])
    st.subheader('Relative historical pressure')
    st.caption(f'Full-history thresholds: Elevated ≥ {thresholds.loc[.75]:,.1f}; High ≥ {thresholds.loc[.9]:,.1f} children. '
               'These are relative load thresholds, not bed-capacity limits.')
    st.altair_chart(pressure_chart(selected, periods if shade else periods.iloc[:0],
                                  {'Historical P75': thresholds.loc[.75], 'Historical P90': thresholds.loc[.9]}), key='pressure_chart')
    st.caption('Daily evidence is retained in every time view. Shading marks qualifying window endpoints, not continuously observed high-load days.')
    if periods.empty:
        st.info('No qualifying strain periods overlap these selected dates. This does not prove operational relief.')
    else:
        st.subheader(f'{len(periods)} strain periods overlap the selection')
        display_columns = {
            'qualifying_start': 'Full run starts', 'qualifying_end': 'Full run ends',
            'qualifying_window_days': 'Full run days', 'qualifying_days_in_selection': 'Days in selection',
            'evidence_coverage_pct': 'Full evidence coverage (%)', 'evidence_peak_load': 'Full evidence peak',
            'evidence_peak_date': 'Peak date', 'end_reason': 'Ending reason',
        }
        st.dataframe(periods[list(display_columns)].rename(columns=display_columns), hide_index=True)
        st.caption('Episode evidence is computed over the complete historical run and can extend outside your selected dates. '
                   'Evidence spans can overlap and must not be summed.')
        st.download_button('Download overlapping strain periods', periods.to_csv(index=False).encode(),
                           'uac_strain_periods.csv', 'text/csv', icon=':material/download:')
    with st.expander('How a strain period is identified'):
        st.write('A 14-calendar-day window qualifies when at least eight reported days are Elevated or High. '
                 'At least eight reports must be available. A strain period is a contiguous run of qualifying window-end dates. '
                 'An unreported day can have a qualifying window based on preceding reports. Insufficient evidence breaks the run; '
                 'a nonqualifying window does not demonstrate relief.')

else:
    st.subheader(f'{granularity} analysis table')
    st.dataframe(summary, hide_index=True, height=400)
    with st.container(horizontal=True):
        st.download_button(f'Download {granularity.lower()} view', summary.to_csv(index=False).encode(),
                           f'uac_{granularity.lower()}_{start}_{end}.csv', 'text/csv', icon=':material/download:')
        st.download_button('Download selected daily data', view_table(selected, 'Daily').to_csv(index=False).encode(),
                           f'uac_daily_{start}_{end}.csv', 'text/csv', icon=':material/download:')
    st.subheader('Reporting review')
    flagged = selected.loc[(selected['transfer_review_flag'] | selected['discharge_review_flag']).fillna(False)]
    st.write(f'{len(flagged)} dates have flow-versus-snapshot review flags; {stats["days"] - stats["reported"]} dates are unreported.')
    st.caption('Daily flows can exceed a custody snapshot because their measurement times differ. These flags do not establish data errors.')
    if not flagged.empty:
        st.dataframe(flagged[['date', 'transferred', 'cbp_custody', 'discharged', 'hhs_care',
                              'transfer_review_flag', 'discharge_review_flag']], hide_index=True)
    st.subheader('Definitions and limitations')
    st.markdown('''
- **Stocks versus flows:** custody and care are snapshots, averaged in weekly/monthly views. Transfers and discharges are flows, summed only over reported days.
- **Coverage:** selected-period coverage divides by days inside the selection; full-period coverage divides by all calendar days in that week or month. Boundary periods are marked partial.
- **Rolling context:** 7-day calculations require 4 reports; 14-day calculations require 8. Filters do not reset rolling histories or pressure thresholds.
- **Backlog pressure:** positive reported net intake in a seven-day window is a proxy. Cumulative net intake cannot reconstruct actual backlog with missing flows.
- **Undefined ratios:** zero transfers, insufficient observations, or missing data display as a dash, never an artificial zero.
- **Relative strain:** historical percentiles identify unusually high loads. Bed capacity, staffing, and clinical needs are not available here.
- **Interpretation:** this is descriptive historical monitoring. Discharges are not independently verified sponsor placements; causal and policy-effect claims are not supported.
''')

st.divider()
st.caption('Source: supplied HHS UAC dataset · Updated notebook analysis · '
           f'Export saved {datetime.fromtimestamp(stamp / 1e9):%d %b %Y %H:%M} (local time)')
