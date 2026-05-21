import os
from core.diagnosis import DiagnosisEngine
from core.healer import HealerEngine
from core.code_analyzer import CodeAnalyzer
from core.code_healer import CodeHealer
from exporters.exporter import Exporter

class MainController:
    """Handles interaction between the View (MainWindow) and the Model (DataModel)."""
    
    def __init__(self, model, view):
        self.model = model
        self.view = view
        
        # Link the controller to the view
        self.view.set_controller(self)
        
    def load_dataset(self, filepath: str):
        """Called by the view when the user selects a file to load."""
        from core.exceptions import FileLoadError
        try:
            message = self.model.load_file(filepath)
            file_type = self.model.file_type
            if file_type == 'dataset':
                df = self.model.get_dataframe()
                if df is not None:
                    self.view.display_data(df, file_type='dataset')
                    self.view.set_status(message, is_error=False)
                else:
                    self.view.set_status("Dataset loaded but dataframe is empty.", is_error=True)
            elif file_type == 'code':
                code_content = self.model.get_code_content()
                if code_content is not None:
                    self.view.display_data(code_content, file_type='code')
                    self.view.set_status(message, is_error=False)
                else:
                    self.view.set_status("Code file loaded but content is empty.", is_error=True)
        except FileLoadError as e:
            self.view.show_error("Load Error", str(e))
            self.view.set_status(str(e), is_error=True)

    def run_diagnostics(self):
        """Initialises the appropriate diagnosis engine depending on the loaded file type."""
        from core.exceptions import AnalysisError
        
        file_type = self.model.file_type
        if not file_type:
            self.view.show_error("Error", "No file loaded to diagnose.")
            return
            
        self.view.set_status("Running diagnostics...", is_error=False)
        self.view.root.update()
        
        try:
            if file_type == 'dataset':
                df = self.model.get_dataframe()
                engine = DiagnosisEngine(df)
                issues = engine.run_diagnostics()
                self.view.display_diagnostics(issues, file_type='dataset')
                
            elif file_type == 'code':
                code_content = self.model.get_code_content()
                filename = self.model.filename
                api_key = self.view.get_api_key()
                
                engine = CodeAnalyzer(code_content, filename, api_key)
                issues = engine.run_diagnostics()
                self.view.display_diagnostics(issues, file_type='code')
                
        except AnalysisError as e:
            self.view.show_error("Diagnostics Error", str(e))
            self.view.set_status(f"Diagnostics failed: {str(e)}", is_error=True)
        except Exception as e:
            self.view.show_error("System Error", f"An unexpected error occurred: {str(e)}")
            self.view.set_status(f"Diagnostics failed: {str(e)}", is_error=True)

    def heal_dataset(self):
        """Initialises the appropriate healer engine to resolve errors, then reloads view contents."""
        from core.exceptions import HealingError, AnalysisError
        
        file_type = self.model.file_type
        if not file_type:
            self.view.show_error("Error", "No file loaded to heal.")
            return
            
        self.view.set_status("Auto-healing...", is_error=False)
        self.view.root.update()
        
        try:
            if file_type == 'dataset':
                df = self.model.get_dataframe()
                healer = HealerEngine(df)
                healed_df = healer.heal_all()
                self.model.df = healed_df
                
                # Refresh UI and re-run diagnostics
                self.view.display_data(healed_df, file_type='dataset')
                self.run_diagnostics()
                
                self.view.show_info("Auto-Heal Success", "The dataset has been auto-healed (duplicates dropped, nulls resolved)!")
                self.view.set_status("Dataset healed successfully!", is_error=False)
                
            elif file_type == 'code':
                code_content = self.model.get_code_content()
                filename = self.model.filename
                api_key = self.view.get_api_key()
                
                # Fetch issues list from view
                last_issues = self.view.last_issues
                if not last_issues or "issues" not in last_issues:
                    self.view.show_error("Error", "Please run diagnostics first to identify issues.")
                    self.view.set_status("Healing requires running diagnostics first.", is_error=True)
                    return
                    
                healer = CodeHealer(code_content, filename, last_issues["issues"], api_key)
                healed_code = healer.heal()
                self.model.code_content = healed_code
                
                # Refresh UI and re-run diagnostics
                self.view.display_data(healed_code, file_type='code')
                self.run_diagnostics()
                
                self.view.show_info("Auto-Heal Success", "The source code has been repaired using AI!")
                self.view.set_status("Code healed successfully!", is_error=False)
                
        except (HealingError, AnalysisError) as e:
            self.view.show_error("Auto-Heal Error", str(e))
            self.view.set_status(f"Healing failed: {str(e)}", is_error=True)
        except Exception as e:
            self.view.show_error("System Error", f"An unexpected error occurred during healing: {str(e)}")
            self.view.set_status(f"Healing failed: {str(e)}", is_error=True)

    def export_dataset(self, filepath: str):
        """Saves the cleaned dataframe or repaired code to the specified file path."""
        file_type = self.model.file_type
        if not file_type:
            self.view.show_error("Error", "No data loaded to export.")
            return
            
        self.view.set_status("Exporting file...", is_error=False)
        
        try:
            if file_type == 'dataset':
                df = self.model.get_dataframe()
                success, message = Exporter.export_file(df, filepath)
                if success:
                    self.view.show_info("Export Success", message)
                    self.view.set_status(message, is_error=False)
                else:
                    self.view.show_error("Export Error", message)
                    self.view.set_status(message, is_error=True)
                    
            elif file_type == 'code':
                code_content = self.model.get_code_content()
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(code_content)
                msg = f"Successfully exported repaired code to {os.path.basename(filepath)}"
                self.view.show_info("Export Success", msg)
                self.view.set_status(msg, is_error=False)
                
        except Exception as e:
            self.view.show_error("Export Error", str(e))
            self.view.set_status(f"Export failed: {str(e)}", is_error=True)
