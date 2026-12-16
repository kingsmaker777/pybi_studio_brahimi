# AI-Use Report — PyBI Studio

**Course:** _______________
**Student name:** _______________
**Student ID:** _______________
**Date submitted:** _______________

---

## Purpose

This report documents every significant use of AI assistance during the development of PyBI Studio, as required by the course assessment guidelines.

---

## AI-Use Log

| # | Prompt (or summary of what I asked) | LLM used | Output summary | Kept / Changed | Problems encountered | How I verified the result |
|---|--------------------------------------|----------|----------------|----------------|----------------------|---------------------------|
| 1 | Instantiate PyBI Studio project from PYBI_STUDIO_PROMPT.md — full scaffold, data loader module, sample datasets | Claude Sonnet (Antigravity) | Full folder structure, `src/data_loader.py`, `pages/1_Load_Data.py`, `src/utils.py`, `app.py`, 3 sample CSVs, `tests/test_data_loader.py`, README, DESIGN_NOTES, AGENTS.md | Kept as-is | — | Ran `pytest tests/test_data_loader.py -v` and confirmed all tests pass; launched app with `streamlit run app.py` and uploaded each sample file |
| 2 | go (Build Phase 1 tests & verify data loader) | Claude Sonnet (Antigravity) | Installed dependencies, self-annealed pandas 2.2+ `pd.to_datetime` behavior and string dtype support in `src/data_loader.py` | Kept with fix | `infer_datetime_format` deprecated in pandas 2.2 and dtype `str` | 10/10 tests passed in `tests/test_data_loader.py` |
| 3 | yes go (Build Phase 2: Data Quality) | Claude Sonnet (Antigravity) | Built `src/quality.py` (missing values, duplicates, IQR outliers, type casting) and `pages/2_Data_Quality.py` | Kept as-is | — | Ran custom test script testing outlier removal, null filling, and type casting |
| 4 | go (Build Phase 3: Charts) | Claude Sonnet (Antigravity) | Built `src/filters.py`, `src/charts.py` (7 Plotly chart types + chart recommendation engine), and `pages/3_Charts.py` | Kept as-is | Inline quote syntax error in ad-hoc test | Created test script, verified all 7 chart builders, filters, and suggestions |
| 5 | go (Build Phase 4: Dashboard) | Claude Sonnet (Antigravity) | Built `src/dashboard.py` (layout management, JSON save/load, standalone HTML export) and `pages/4_Dashboard.py` | Kept as-is | — | Verified HTML generation (17 KB standalone file) and JSON layout save/load |
| 6 | go (Build Phase 5: Machine Learning) | Claude Sonnet (Antigravity) | Built `src/ml.py` (auto classification/regression detection, 3 models, metrics, feature importance, explanations), `pages/5_Machine_Learning.py`, and `tests/test_ml.py` | Kept as-is | — | Ran `pytest` on both test files: 26 passed in 9.65s |
| 7 | how to run app / ? | Claude Sonnet / Gemini | Started Streamlit background daemon and provided localhost URL and PowerShell command instructions | Kept as-is | Server restart notification | Verified process running on port 8501 |
| 8 | is my project saved ? | Gemini (Antigravity) | Inspected hard disk file tree to verify all files are persistently saved on disk | Kept as-is | — | Checked PowerShell `Get-ChildItem` file list |
| 9 | put every prompt or question i demanded from u or i will demand in future in a txt file | Gemini (Antigravity) | Created `user_prompts.txt` and updated standing directives in `AGENTS.md` | Kept as-is | — | Confirmed file creation and content |
| 10 | ModuleNotFoundError: No module named 'statsmodels' in 5_Machine_Learning.py | Gemini (Antigravity) | Removed `trendline="ols"` from `px.scatter()` to respect stack constraint; kept green dashed ideal fit line | Kept with fix | `px.scatter(..., trendline="ols")` requires optional `statsmodels` library | Ran `pytest`, 26 tests passed; app displays Actual vs Predicted with ideal reference line |
| 11 | ImportError: Styler.background_gradient requires matplotlib in 2_Data_Quality.py | Gemini (Antigravity) | Replaced `Styler.background_gradient()` with pure-Python `Styler.map()` cell highlighting to avoid adding `matplotlib` | Kept with fix | `pandas.Styler.background_gradient` requires optional `matplotlib` library | Verified outlier table styling renders HTML without `matplotlib` and ran `pytest` (26 passed) |
| 12 | ValueError: 3 columns passed, passed data had 1 columns in 5_Machine_Learning.py classification | Gemini (Antigravity) | Updated `src/ml.py` to pass full class `labels` to `confusion_matrix()` and `5_Machine_Learning.py` to align class names with matrix dimensions | Kept with fix | Test split lacked some rare classes, causing `confusion_matrix` shape to mismatch `label_enc.classes_` | Added multi-class imbalanced test and ran `pytest` |

---

## Reflection questions

**1. What did the AI do well?**

_Fill in after completing the project._

**2. What did you have to correct or change, and why?**

_Fill in after completing the project._

**3. What did you learn from reading and testing the generated code?**

_Fill in after completing the project._

**4. What would you do differently next time?**

_Fill in after completing the project._

---

## Evidence

Screenshots are stored in `reports/evidence/`. Each screenshot shows the app running on a different dataset with the page name visible.
