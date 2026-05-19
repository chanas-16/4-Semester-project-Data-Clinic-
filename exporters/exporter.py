import pandas as pd
import os

class Exporter:
    """Handles exporting a Pandas DataFrame back to various file formats."""
    
    @staticmethod
    def export_file(df: pd.DataFrame, filepath: str) -> tuple[bool, str]:
        """
        Exports the given DataFrame to the target filepath based on its extension.
        Returns a tuple (success: bool, message: str)
        """
        if df is None:
            return False, "No data available to export."
            
        ext = os.path.splitext(filepath)[1].lower()
        
        try:
            if ext == '.csv':
                df.to_csv(filepath, index=False)
            elif ext in ['.xls', '.xlsx']:
                df.to_excel(filepath, index=False)
            elif ext == '.json':
                df.to_json(filepath, orient='records', indent=4)
            else:
                return False, f"Unsupported file extension for export: {ext}"
                
            return True, f"Successfully exported cleaned dataset to {os.path.basename(filepath)}"
        except Exception as e:
            return False, f"Export failed: {str(e)}"
