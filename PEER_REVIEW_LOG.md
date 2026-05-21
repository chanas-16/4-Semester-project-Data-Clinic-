# Project Peer Review & Inspection Log

This document outlines the peer review process, checklists, and inspections conducted during the development of the **DataClinic** application.

---

## 1. Peer Review Process Overview

We adopted two primary peer review techniques:
1. **Fagan-style Code Inspections:** A formal process where team members analyzed code structure, exception handling, and logical compliance against a standard checklist.
2. **Technical Walkthroughs:** An informal review where the developer walked other team members through the control flow (MVC routing and Groq API response handling) to verify UX smoothness and data integrity.

---

## 2. Code Inspection Checklist

During reviews, code was inspected against the following quality criteria:

| Category | Checklist Item | Status (Pass/Fail) |
| :--- | :--- | :---: |
| **Architecture** | Is the code separated into model, view, and controller packages? | Pass |
| **Logic** | Does it avoid hardcoding API keys (e.g. using environmental variables or UI input)? | Pass |
| **Error Handling** | Are generic `try-except Exception` blocks avoided for critical operations? | Pass |
| **Data Integrity** | Do data cleaning functions alter data in-place on copies rather than damaging raw user files? | Pass |
| **Performance** | Are large datasets displayed in pages/subsets to prevent UI locking? | Pass |
| **Testing** | Are functions covered by unit tests? | Pass |

---

## 3. Peer Review Meeting Log

Below is the record of findings identified during inspections and their resolution status:

### Meeting 1: Architecture and Error Handling Review
* **Date:** May 10, 2026
* **Reviewers:** Team Members & Peers
* **Role/Assignee:** Lead Developer (Refactoring)
* **Findings & Action Items:**

| File Inspected | Finding Description | Severity | Resolution Status |
| :--- | :--- | :---: | :--- |
| `controllers/main_controller.py` | UI would show raw backend Python tracebacks on error rather than graceful alerts. | **Medium** | **Fixed**: Refactored to pass custom exception error strings to `MainWindow.show_error()`. |
| `models/data_model.py` | Returns boolean success codes rather than raising exceptions, violating Pythonic design. | **Low** | **Fixed**: Refactored functions to raise custom exceptions (`FileLoadError`). |
| `views/main_window.py` | Groq API key input was hardcoded in test scripts. | **High** | **Fixed**: Added dotenv support (`.env`) and UI inputs for keys. |

---

### Meeting 2: Data Cleaning & Testing Inspection
* **Date:** May 19, 2026
* **Reviewers:** Team Members & Peers
* **Role/Assignee:** Test Engineer
* **Findings & Action Items:**

| File Inspected | Finding Description | Severity | Resolution Status |
| :--- | :--- | :---: | :--- |
| `core/healer.py` | Data imputation code used `inplace=True` on selected columns, which failed silently under newer Pandas versions. | **High** | **Fixed**: Replaced with explicit assignment: `df[col] = df[col].fillna(value)`. |
| `tests/` | Total lack of testing framework. Automated verifications were absent. | **High** | **Fixed**: Created `tests/` package and added mock validation tests. |
| `views/main_window.py` | Switching theme (Light/Dark) did not refresh the Matplotlib canvas background color. | **Low** | **Fixed**: Connected the color theme toggles to canvas rebuild callbacks. |

---

## 4. Learning Outcomes & Team Roles

### Roles Summary
* **Developer/Architect:** Managed MVC structure, UI layout creation, and Matplotlib visualizations.
* **Database/Quality Assurance (QA) Specialist:** Managed data cleaning engine, implemented exceptions, and wrote unit testing assertions.
* **Release/Deployment Manager:** Handled repository version control and compiled standalone executable builds.

### Learning Outcomes
* Mastered code separation using the **MVC design pattern** in desktop applications.
* Understood the importance of **Automated Regression Testing** (catching Pandas Copy-on-Write issues).
* Gained experience with **LLM API integration** for building diagnostics workflows.
* Learned how packaging systems like **PyInstaller** bundle GUI runtimes.
