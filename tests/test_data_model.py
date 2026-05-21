import unittest
import os
import tempfile
import pandas as pd
from models.data_model import DataModel
from core.exceptions import FileLoadError

class TestDataModel(unittest.TestCase):
    def setUp(self):
        self.model = DataModel()
        self.temp_dir = tempfile.TemporaryDirectory()
        
    def tearDown(self):
        self.temp_dir.cleanup()
        
    def test_load_nonexistent_file(self):
        with self.assertRaises(FileLoadError):
            self.model.load_file(os.path.join(self.temp_dir.name, "missing.csv"))
            
    def test_load_csv_dataset(self):
        csv_path = os.path.join(self.temp_dir.name, "test.csv")
        df = pd.DataFrame({"col1": [1, 2], "col2": ["a", "b"]})
        df.to_csv(csv_path, index=False)
        
        msg = self.model.load_file(csv_path)
        self.assertEqual(self.model.file_type, 'dataset')
        self.assertIsNotNone(self.model.get_dataframe())
        self.assertEqual(self.model.get_dataframe().shape, (2, 2))
        self.assertIn("Loaded dataset", msg)
        
    def test_load_code_file(self):
        py_path = os.path.join(self.temp_dir.name, "test.py")
        code = "def foo():\n    return 42\n"
        with open(py_path, 'w', encoding='utf-8') as f:
            f.write(code)
            
        msg = self.model.load_file(py_path)
        self.assertEqual(self.model.file_type, 'code')
        self.assertIsNotNone(self.model.get_code_content())
        self.assertEqual(self.model.get_code_content(), code)
        self.assertIn("Loaded code file", msg)

if __name__ == '__main__':
    unittest.main()
