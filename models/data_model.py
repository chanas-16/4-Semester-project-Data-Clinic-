import pandas as pd
import os

class DataModel:
    def __init__(self):
        self.df = None
        self.code_content = None
        self.filename = None
        self.file_type = None  # 'dataset' or 'code'

    def load_file(self, filepath: str) -> str:
        """
        Loads a file dynamically. Tabular files are parsed as pandas DataFrames,
        while programming scripts/code are read as raw text.
        Raises FileLoadError if loading fails.
        """
        from core.exceptions import FileLoadError

        if not os.path.exists(filepath):
            raise FileLoadError("File does not exist.")

        self.filename = os.path.basename(filepath)
        ext = os.path.splitext(filepath)[1].lower()

        # Define extensions
        dataset_exts = {'.csv', '.xlsx', '.xls', '.json'}
        code_exts = {
            '.py', '.js', '.ts', '.html', '.css', '.cpp', '.c', 
            '.h', '.java', '.cs', '.go', '.rs', '.php', '.sh', '.sql'
        }

        try:
            if ext in dataset_exts:
                # Load as dataset
                if ext == '.csv':
                    self.df = pd.read_csv(filepath)
                elif ext in {'.xls', '.xlsx'}:
                    self.df = pd.read_excel(filepath)
                elif ext == '.json':
                    self.df = pd.read_json(filepath)
                
                self.file_type = 'dataset'
                self.code_content = None
                return f"Loaded dataset {self.filename} ({self.df.shape[0]} rows, {self.df.shape[1]} columns)"
                
            else:
                # Load as code/text
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    self.code_content = f.read()
                
                self.file_type = 'code'
                self.df = None
                
                total_lines = len(self.code_content.splitlines())
                return f"Loaded code file {self.filename} ({total_lines} lines)"
                
        except Exception as e:
            self.df = None
            self.code_content = None
            self.file_type = None
            self.filename = None
            raise FileLoadError(f"Error loading file: {str(e)}") from e

    def get_dataframe(self) -> pd.DataFrame:
        """Returns the currently loaded DataFrame, or None if no data is loaded."""
        return self.df

    def get_code_content(self) -> str:
        """Returns the currently loaded code content, or None if no code is loaded."""
        return self.code_content
