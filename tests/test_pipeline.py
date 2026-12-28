from pathlib import Path
from io import StringIO
import unittest
import pandas as pd
from pandas.testing import assert_frame_equal

from uac_analytics.pipeline import build_tables

ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def test_raw_source_reproduces_every_export(self):
        tables = build_tables(ROOT / 'data/raw/hhs_uac_daily.csv')
        self.assertEqual(len(tables), 10)
        for name, actual in tables.items():
            with self.subTest(table=name):
                # Compare serialized tables, normalizing nullable pandas types to CSV types.
                actual = pd.read_csv(StringIO(actual.to_csv(index=False)))
                expected = pd.read_csv(ROOT / 'outputs/uac_analysis' / f'{name}.csv')
                for col in actual.select_dtypes(include='datetime').columns:
                    expected[col] = pd.to_datetime(expected[col])
                assert_frame_equal(actual.reset_index(drop=True), expected.reset_index(drop=True),
                                   check_dtype=False, check_index_type=False, check_exact=False)


if __name__ == '__main__':
    unittest.main()
