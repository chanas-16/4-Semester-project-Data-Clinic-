import pandas as pd

class HealerEngine:
    """Provides methods to automatically heal/resolve dataset errors."""
    
    def __init__(self, df: pd.DataFrame):
        # We work on a copy so we can show a before/after diff
        self.df = df.copy()
        
    def heal_all(self) -> pd.DataFrame:
        """
        Applies basic auto-healing rules:
        - Drops exact duplicate rows
        - Fills numeric nulls with the median
        - Fills categorical/string nulls with 'Unknown'
        """
        # 1. Drop duplicates
        self.df.drop_duplicates(inplace=True)
        
        # 2. Fill Nulls
        for col in self.df.columns:
            if self.df[col].isnull().sum() > 0:
                if pd.api.types.is_numeric_dtype(self.df[col]):
                    # Fill numeric with median
                    median_val = self.df[col].median()
                    self.df[col] = self.df[col].fillna(median_val)
                else:
                    # Fill object/string with 'Unknown'
                    self.df[col] = self.df[col].fillna('Unknown')
                    
        return self.df
