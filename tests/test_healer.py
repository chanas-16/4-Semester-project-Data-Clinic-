import unittest
import pandas as pd
import numpy as np
from core.healer import HealerEngine

class TestHealerEngine(unittest.TestCase):
    def test_heal_all(self):
        # Create a dataframe with issues
        data = {
            "col_num": [10.0, 10.0, 20.0, np.nan],
            "col_cat": ["A", "A", "B", None]
        }
        df = pd.DataFrame(data)
        
        healer = HealerEngine(df)
        healed_df = healer.heal_all()
        
        # Verify duplicate row is dropped (4 rows down to 3)
        self.assertEqual(len(healed_df), 3)
        
        # Verify numeric null filled with median (median of 10.0 and 20.0 is 15.0)
        self.assertEqual(healed_df.loc[3, "col_num"], 15.0)
        
        # Verify categorical null filled with 'Unknown'
        self.assertEqual(healed_df.loc[3, "col_cat"], 'Unknown')

if __name__ == '__main__':
    unittest.main()
