# Project Report: Software Process Model, SPI, and Lehman's Laws

This document serves as a detailed guide and draft content to assist you in completing your final semester project report. It maps your project's development directly to the requirements in the academic rubric.

---

## 1. Process Model Implementation & Justification

### Model Chosen: Incremental & Agile Development
For the development of **DataClinic**, we implemented an **Agile (Scrum-lite)** process model combined with **Incremental Releases**. 

### Justification
1. **Changing API Requirements:** Since our application relies on external LLMs (via the Groq API), API features, models, and rate limits change rapidly. An agile approach allowed us to adapt our core AI modules iteratively.
2. **Distinct Functional Areas:** The app has two distinct features: **Tabular Dataset Healing** (local CPU engine) and **Code Diagnostics** (external LLM API). An incremental model allowed us to build, test, and release the tabular database features first, followed by the code diagnostic engine, and finally the UI layout.
3. **Continuous Feedback Integration:** Developing user interfaces using GUI toolkits like `customtkinter` requires frequent layout adjustments and usability reviews. Sprints allowed us to gather immediate user feedback on visual tabs and chart animations to refine the UX progressively.

---

## 2. Software Process Improvement (SPI)

Throughout the semester, we executed several SPI activities to transition our project from a basic prototype to production-grade software:

1. **Architectural Restructuring (MVC Pattern):**
   * **Before:** UI elements, backend processing, and business logic were tightly coupled in single-file scripts.
   * **Improvement:** Decoupled the codebase into a clean **Model-View-Controller (MVC)** architecture. View files (`main_window.py`) focus strictly on layouts and callbacks; controller files (`main_controller.py`) handle actions; and core engines (`healer.py`, `diagnosis.py`) handle algorithms.
2. **Defensive Error Handling:**
   * **Before:** Program caught generic Python exceptions (`except Exception:`) which masked logical failures or crashed the GUI on network timeouts.
   * **Improvement:** Created a custom exception hierarchy (`core/exceptions.py`) including `FileLoadError`, `AnalysisError`, and `HealingError`. This prevents GUI crashes and returns meaningful error alerts to the user.
3. **Introduction of Automated Testing & CI:**
   * **Before:** Code changes were verified manually by launching the application and loading sample datasets.
   * **Improvement:** Added a unit test suite under `/tests` and automated execution using a local test runner (`run_tests.py`) and a GitHub Actions CI workflow to run tests automatically on code push.

### Real Bug Discovered via SPI Testing
During the addition of unit tests (`tests/test_healer.py`), we discovered a critical bug in the legacy dataset cleaning code:
* **The Bug:** The line `self.df[col].fillna(value, inplace=True)` failed under modern pandas releases (2.2+) due to Copy-on-Write limitations. The dataframe values were never actually updated, and the data remained corrupt.
* **The Fix:** Automated tests caught this assertion error. We refactored the code to assign the output directly: `self.df[col] = self.df[col].fillna(value)`.

---

## 3. Justification of Lehman’s Laws of Software Evolution

Our semester project directly demonstrates several of Lehman’s Laws of Software Evolution:

### I. Law of Continuing Change (1st Law)
> *“An E-type system must be continually adapted else it becomes progressively less satisfactory in use.”*
* **Justification:** DataClinic operates in an environment where dataset formats (CSV, Excel versions) and AI API models evolve. If we do not continuously update the engine to support new models (like migrating from Llama-3 to Llama-3.1) and library syntax changes, the application becomes obsolete.

### II. Law of Increasing Complexity (2nd Law)
> *“As an evolving program is modified, its complexity, and therefore its utility, tends to increase unless work is done to maintain or reduce it.”*
* **Justification:** Adding features like Matplotlib graphs, KPI dashboards, and AI refactoring caused our UI file to balloon to nearly 600 lines. To prevent code rot and keep the project maintainable, we modularized logic out of the UI and into dedicated engines (`core/healer.py`, `core/code_analyzer.py`).

### VIII. Law of Feedback Systems (8th Law)
> *“E-type evolution processes constitute multi-loop, multi-input, multi-agent feedback systems and must be treated as such for significant improvement.”*
* **Justification:** The project evolution was driven by multiple feedback loops: compiler warnings, unit tests failing, and manual peer review observations. Integrating these feedback sources led directly to our SPI milestones (e.g., custom exception integration and pandas syntax fixes).

---

## 4. Software Deployment Management

To deploy the application to users without requiring them to install Python, configure virtual environments, or run terminal commands, we designed a packaging pipeline:

* **Packaging Engine:** We configured `PyInstaller` to bundle the application.
* **Automation Script (`build_app.py`):** Automatically locates the local CustomTkinter asset directory, bundles its themes/fonts/assets into PyInstaller's `--add-data` directive, compiles all dependencies (Pandas, Numpy, Matplotlib), and generates a single standalone executable (`dist/main.exe`).
* **Deployment Validation:** The output `.exe` was successfully verified on Windows machines as a self-contained, double-clickable app.
