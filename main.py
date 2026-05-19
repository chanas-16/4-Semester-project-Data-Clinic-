import sys
import customtkinter as ctk
from views.main_window import MainWindow
from models.data_model import DataModel
from controllers.main_controller import MainController

def main():
    # Load environment variables from local .env if it exists
    import os
    if os.path.exists(".env"):
        with open(".env", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    os.environ[key.strip()] = val.strip().strip('"').strip("'")

    # Set default appearance and theme
    ctk.set_appearance_mode("System")  # Options: "System", "Dark", "Light"
    ctk.set_default_color_theme("blue")  # Options: "blue", "green", "dark-blue"

    
    root = ctk.CTk()
    
    # Initialize MVC components
    model = DataModel()
    view = MainWindow(root)
    controller = MainController(model, view)
    
    # Start the Tkinter event loop
    root.mainloop()

if __name__ == "__main__":
    main()

