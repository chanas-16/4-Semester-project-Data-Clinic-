# DataClinic: AI Code & Dataset Healer

A modern desktop application built with Python and CustomTkinter that serves as an **AI-powered Code Debugger & Refactorer** (via the Groq API) and a **Local Tabular Dataset Cleaner** (CSV, Excel, JSON).

It features a sleek, theme-responsive dark/light mode interface with dynamic tab views, interactive KPI metrics, and embedded analytics visualization.

## Key Features

### 💻 Code Diagnostics & Healing (AI-Powered)
* **Multi-Language Support**: Analyze and repair scripts written in Python, JavaScript, TypeScript, C++, C, Java, HTML, CSS, Go, Rust, PHP, Shell Script, and SQL.
* **AI Diagnostics**: Connects to the Groq API (using `llama-3.1-8b-instant` model) to inspect source files for syntax errors, logical bugs, security vulnerabilities, performance bottlenecks, and style issues.
* **AI Auto-Healing**: Automatically refactors the code to resolve issues while maintaining imports, structure, comments, and spacing.
* **Visual Breakdown**: Dynamic vertical bar charts showing the breakdown of issues by severity (Critical, Warning, Info).

### 📊 Tabular Dataset Diagnostics & Healing (Local Engine)
* **Multi-Format Loader**: Open `.csv`, `.xlsx`, `.xls`, and `.json` files.
* **Automatic Issue Detection**: Identifies row counts, column types, duplicate entries, missing (null) values, and outliers (using the IQR algorithm).
* **Local Cleaning Engine**: Auto-heals datasets by dropping duplicate rows, filling numeric nulls with column medians, and replacing missing category values.
* **Visual Quality Reports**: Embedded Matplotlib graphs depicting health scores per column.

---

## Tech Stack
* **UI Framework**: CustomTkinter (Modernized Tkinter wrapper)
* **Data Processing**: Pandas, NumPy
* **Data Visuals**: Matplotlib
* **AI Engine**: Groq Python SDK (utilizing Llama 3.1)
* **File Parser**: Openpyxl (Excel parsing support)

---

## Installation & Setup

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   cd YOUR_REPO_NAME
   ```

2. **Set up a Virtual Environment**:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   source venv/bin/activate  # On macOS/Linux
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Add your Groq API Key**:
   Create a `.env` file in the root directory:
   ```env
   GROQ_API_KEY=gsk_your_actual_api_key_here
   ```

---

## Running the Application

Execute the entry point:
```bash
python main.py
```
