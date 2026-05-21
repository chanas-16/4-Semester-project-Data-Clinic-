import unittest
import pandas as pd
import numpy as np
from core.diagnosis import DiagnosisEngine

class TestDiagnosisEngine(unittest.TestCase):
    def test_run_diagnostics(self):
        # Create a dataframe with specific issues:
        # - 1 duplicate row
        # - col_num: numeric, has nulls (NaN) and an outlier (1000)
        # - col_cat: categorical, has nulls (None)
        data = {
            "col_num": [10.0, 10.0, 12.0, np.nan, 11.0, 1000.0],
            "col_cat": ["A", "A", "B", None, "B", "A"]
        }
        df = pd.DataFrame(data)
        
        engine = DiagnosisEngine(df)
        issues = engine.run_diagnostics()
        
        # Verify row and column counts
        self.assertEqual(issues["total_rows"], 6)
        self.assertEqual(issues["total_cols"], 2)
        
        # Verify duplicate count (row 1 is a duplicate of row 0)
        self.assertEqual(issues["duplicates"], 1)
        
        # Verify columns info
        col_num_info = issues["columns"]["col_num"]
        self.assertEqual(col_num_info["nulls"], 1)
        self.assertEqual(col_num_info["outliers"], 1)
        
        col_cat_info = issues["columns"]["col_cat"]
        self.assertEqual(col_cat_info["nulls"], 1)
        self.assertEqual(col_cat_info["outliers"], 0)
        
        # Verify health scores are within bounds
        self.assertTrue(0 <= col_num_info["health_score"] <= 100)
        self.assertTrue(0 <= col_cat_info["health_score"] <= 100)

if __name__ == '__main__':
    unittest.main()
