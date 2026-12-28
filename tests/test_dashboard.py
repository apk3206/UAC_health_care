from datetime import date
from pathlib import Path
import unittest

import pandas as pd
from pandas.testing import assert_frame_equal
from streamlit.testing.v1 import AppTest

from uac_analytics.dashboard_data import DATA_PATH, kpis, load_daily, overlapping_strain_periods, select_dates, view_table
from uac_analytics.charts import time_series
from uac_analytics.analysis import extract_strain_periods

ROOT = Path(__file__).resolve().parents[1]


class AnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.daily = load_daily()

    def test_notebook_parity(self):
        for granularity in ['Weekly', 'Monthly']:
            actual = view_table(self.daily, granularity).drop(columns='cumulative_reported_net_in_selection')
            expected = pd.read_csv(DATA_PATH.parent / f'{granularity.lower()}_analysis.csv')
            for col in actual.select_dtypes(include='datetime').columns:
                expected[col] = pd.to_datetime(expected[col])
            assert_frame_equal(actual, expected, check_dtype=False)
        actual = extract_strain_periods(self.daily)
        expected = pd.read_csv(DATA_PATH.parent / 'strain_periods.csv')
        for col in actual.select_dtypes(include='datetime').columns:
            expected[col] = pd.to_datetime(expected[col])
        assert_frame_equal(actual, expected, check_dtype=False)

    def test_partial_periods(self):
        subset = select_dates(self.daily, '2023-01-22', '2023-01-25')
        week = view_table(subset, 'Weekly')
        self.assertEqual(week['days_in_range'].tolist(), [1, 3])
        self.assertEqual(week['reported_days'].tolist(), [1, 3])
        self.assertTrue(week['partial_period'].all())
        self.assertEqual(week['net_intake_reported_sum'].sum(), subset['net_intake'].sum())
        month = view_table(subset, 'Monthly').iloc[0]
        self.assertEqual(month['coverage_in_range_pct'], 100)
        self.assertAlmostEqual(month['coverage_full_period_pct'], 400 / 31)

    def test_missing_only_and_zero_denominator(self):
        subset = select_dates(self.daily, '2023-01-13', '2023-01-21')
        result = kpis(subset)
        self.assertEqual(result['reported'], 0)
        self.assertIsNone(result['latest'])
        self.assertTrue(pd.isna(result['net']))
        for granularity in ['Weekly', 'Monthly']:
            self.assertTrue(view_table(subset, granularity)['net_intake_reported_sum'].isna().all())
        zero = self.daily.loc[self.daily['transferred'].eq(0)].iloc[:1]
        self.assertFalse(zero.empty)
        self.assertTrue(pd.isna(kpis(zero)['offset']))

    def test_filter_preserves_context_and_rebases_cumulative(self):
        subset = select_dates(self.daily, '2023-09-01', '2023-09-15')
        periods = overlapping_strain_periods(self.daily, '2023-09-01', '2023-09-15')
        self.assertEqual(len(periods), 1)
        self.assertEqual(periods.iloc[0]['qualifying_start'], pd.Timestamp('2023-08-27'))
        self.assertEqual(periods.iloc[0]['qualifying_days_in_selection'], 15)
        result = view_table(subset, 'Daily')
        self.assertEqual(result['cumulative_reported_net_in_selection'].dropna().iloc[0], subset['net_intake'].dropna().iloc[0])
        self.assertEqual(kpis(subset)['volatility'], subset.iloc[-1]['volatility_index'])

    def test_charts_preserve_unknown_gaps(self):
        subset = select_dates(self.daily, '2023-01-12', '2023-01-23')
        chart = time_series(subset, 'date', {'Load': 'total_system_load'}, 'Children')
        data = chart.data
        self.assertTrue(data.loc[data['Date'].eq('2023-01-13'), 'Value'].isna().all())
        observed = data.dropna(subset=['Value'])
        self.assertNotEqual(observed.iloc[0]['Segment'], observed.iloc[1]['Segment'])
        chart.to_dict()  # Validate the Vega-Lite schema.

    def test_no_strain_in_complete_dataset(self):
        frame = self.daily.copy()
        frame['sustained_pressure'] = False
        result = overlapping_strain_periods(frame, frame['date'].min(), frame['date'].max())
        self.assertTrue(result.empty)
        self.assertIn('visible_start', result.columns)


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(ROOT / 'streamlit_app.py'), default_timeout=30).run()
        self.assertFalse(self.app.exception)

    def assert_healthy(self):
        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)

    def test_controls_and_views(self):
        at = self.app
        self.assertEqual(len(at.metric), 6)
        self.assertEqual(at.metric[0].value, '2,502')
        self.assertEqual(at.metric[1].value, '-32,212')
        self.assertEqual(at.metric[5].value, '67.0%')
        for granularity in ['Daily', 'Weekly', 'Monthly']:
            at.segmented_control(key='granularity').set_value(granularity).run()
            self.assert_healthy()
            for section in ['Intake & backlog', 'Strain periods', 'Data & definitions', 'Overview']:
                at.segmented_control(key='section').set_value(section).run()
                self.assert_healthy()
        at.multiselect(key='load_metrics').set_value([]).run()
        self.assertTrue(any('Select at least one metric' in alert.value for alert in at.info))
        at.segmented_control(key='section').set_value('Intake & backlog').run()
        at.multiselect(key='flow_metrics').set_value([]).run()
        self.assert_healthy()
        at.segmented_control(key='section').set_value('Strain periods').run()
        at.toggle(key='strain_shading').set_value(False).run()
        self.assert_healthy()

    def test_missing_range_and_incomplete_selection(self):
        at = self.app
        at.date_input(key='date_range').set_value((date(2023, 1, 13), date(2023, 1, 21))).run()
        self.assert_healthy()
        self.assertEqual(at.metric[0].value, '—')
        self.assertEqual(at.metric[1].value, '—')
        self.assertEqual(at.metric[5].value, '0.0%')
        at.segmented_control(key='section').set_value('Data & definitions').run()
        self.assert_healthy()
        self.assertTrue(at.dataframe[0].value['net_intake_reported_sum'].isna().all())
        at.date_input(key='date_range').set_value((date(2023, 1, 13),)).run()
        self.assertFalse(at.exception)
        self.assertTrue(any('Select both' in alert.value for alert in at.info))

    def test_partial_selection_updates_kpis_and_exports(self):
        at = self.app
        at.date_input(key='date_range').set_value((date(2023, 1, 22), date(2023, 1, 25))).run()
        self.assert_healthy()
        self.assertEqual(at.metric[5].value, '100.0%')
        at.segmented_control(key='section').set_value('Data & definitions').run()
        table = at.dataframe[0].value
        self.assertEqual(table['days_in_range'].sum(), 4)
        self.assertTrue(table['partial_period'].all())
        at.segmented_control(key='section').set_value('Strain periods').run()
        self.assert_healthy()
        self.assertTrue(any('No qualifying strain periods' in alert.value for alert in at.info))


if __name__ == '__main__':
    unittest.main()
