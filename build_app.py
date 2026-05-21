import os
import sys
import subprocess

def build():
    print("========================================")
    print("Building DataClinic Executable via PyInstaller")
    print("========================================")
    
    # 1. Install pyinstaller if not present in environment
    try:
        import PyInstaller
    except ImportError:
        print("PyInstaller not found in environment. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        
    # 2. Get customtkinter module path to bundle resources (themes, fonts, etc.)
    import customtkinter
    ctk_path = os.path.dirname(customtkinter.__file__)
    print(f"CustomTkinter path: {ctk_path}")
    
    # 3. Execute PyInstaller command
    # Bundle as a single file, hiding the command prompt console (--noconsole)
    # Explicitly include the customtkinter resources folder
    cmd = [
        "pyinstaller",
        "--noconfirm",
        "--onefile",
        "--noconsole",
        f"--add-data={ctk_path}{os.pathsep}customtkinter",
        "main.py"
    ]
    
    print(f"Executing: {' '.join(cmd)}")
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        print("\nBuild succeeded! Standalone executable created in 'dist/' directory.")
    else:
        print("\nBuild failed.")
        sys.exit(result.returncode)

if __name__ == '__main__':
    build()
