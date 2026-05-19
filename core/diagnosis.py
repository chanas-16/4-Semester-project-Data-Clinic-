import pandas as pd
import numpy as np

class DiagnosisEngine:
    """Analyzes a Pandas DataFrame to find dataset errors/issues."""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        
    def run_diagnostics(self) -> dict:
        """
        Runs all checks and returns a dictionary of issues.
        """
        issues = {
            "total_rows": len(self.df),
            "total_cols": len(self.df.columns),
            "duplicates": int(self.df.duplicated().sum()),
            "columns": {}
        }
        
        for col in self.df.columns:
            col_data = self.df[col]
            null_count = int(col_data.isnull().sum())
            
            # Simple outlier detection for numeric columns using IQR
            outliers = 0
            if pd.api.types.is_numeric_dtype(col_data):
                Q1 = col_data.quantile(0.25)
                Q3 = col_data.quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                outliers = int(((col_data < lower_bound) | (col_data > upper_bound)).sum())
                
            # Calculate a basic health score (100 is perfect)
            # Deduct points for nulls and outliers
            health_score = 100
            if len(self.df) > 0:
                health_score -= (null_count / len(self.df)) * 50
                health_score -= (outliers / len(self.df)) * 20
                
            health_score = max(0, min(100, round(health_score)))
            
            issues["columns"][col] = {
                "dtype": str(col_data.dtype),
                "nulls": null_count,
                "outliers": outliers,
                "health_score": health_score
            }
            
        return issues
