# PyBI Studio: Project Prompt for Antigravity

Give this whole file to the agent (or save it in your project as `AGENTS.md` / `PROJECT\\\_BRIEF.md`).

\---

## 1\. Goal

Build **PyBI Studio**: a Python application that lets a non-programmer explore any dataset, build interactive visualizations, and get simple ML results. It is inspired by Business Intelligence tools such as Power BI.

**Critical requirement:** it must work on any CSV/Excel dataset (business, education, engineering...) with NO source code changes. Never hardcode column names.

## 2\. Stack

* Python
* Streamlit (UI)
* pandas (data handling)
* Plotly (interactive charts)
* scikit-learn (machine learning)

Keep the stack simple. Do not add libraries without asking me first.

## 3\. Features

One page/tab per feature:

1. **Load Data**: upload CSV/Excel, preview the data, show rows, columns and detected types.
2. **Data Quality**: show missing values, duplicates, outliers and type issues. Let the user fix them (drop/fill missing values, remove duplicates, change column types).
3. **Charts**: the user picks columns and chart type (bar, line, scatter, histogram, box, pie, heatmap). Include filters (category and numeric range) and KPI cards (sum, mean, count, min, max).

   * Original feature: a "Suggest charts" button that recommends chart types based on the types of the selected columns.
4. **Dashboard**: the user adds several charts and KPIs to one page, exports it as a standalone HTML file, and saves/loads the dashboard layout as a JSON file.
5. **Machine Learning**: the user picks a target column and feature columns.

   * Auto-detect classification vs regression.
   * Train simple models (Logistic/Linear Regression, Decision Tree, Random Forest).
   * Show metrics (accuracy and confusion matrix, or R2 and MAE), feature importance, and a plain-language explanation of the results.

## 4\. Folder structure (use exactly this)

```
pybi-studio/
├── app.py                  # Streamlit entry point
├── requirements.txt        # Python dependencies
├── README.md               # How to install and run
├── DESIGN\\\_NOTES.md         # Architecture and why each design choice was made
├── AGENTS.md               # Standing rules for the AI agent
├── .gitignore
│
├── src/
│   ├── \\\_\\\_init\\\_\\\_.py
│   ├── data\\\_loader.py      # Load CSV/Excel, detect column types
│   ├── quality.py          # Missing values, duplicates, outliers, fixes
│   ├── charts.py           # Chart builders and chart suggestions
│   ├── filters.py          # Category/range filters and KPI calculations
│   ├── dashboard.py        # Dashboard layout, HTML export, JSON save/load
│   ├── ml.py               # Model training, metrics, explanations
│   └── utils.py            # Small shared helpers
│
├── pages/                  # Streamlit pages (UI only, logic stays in src/)
│   ├── 1\\\_Load\\\_Data.py
│   ├── 2\\\_Data\\\_Quality.py
│   ├── 3\\\_Charts.py
│   ├── 4\\\_Dashboard.py
│   └── 5\\\_Machine\\\_Learning.py
│
├── data/
│   └── samples/            # 3 datasets from different domains
│       ├── business\\\_sales.csv
│       ├── education\\\_students.csv
│       └── engineering\\\_sensors.csv
│
├── exports/                # Generated dashboards (git-ignored)
│
├── tests/
│   ├── test\\\_data\\\_loader.py
│   └── test\\\_ml.py
│
└── reports/                # Submission documents
    ├── technical\\\_report.md
    ├── ai\\\_use\\\_report.md
    └── evidence/           # Screenshots of the app on different datasets
```

Rule: **logic lives in `src/`, screens live in `pages/`**. Pages only call functions from `src/` and display results.

## 5\. Code rules

I must be able to explain, modify and debug every line in a live demo.

* Short functions with clear names.
* A comment or docstring on every function explaining what it does and why.
* Simple, beginner-friendly code. No clever tricks.
* Keep each file under about 200 lines. Split if it grows.
* Handle errors with clear user-facing messages (empty file, unsupported format, wrong column types, too few rows for ML).
* No hardcoded column names or dataset-specific logic anywhere.

## 6\. Deliverables

* Working app, runnable with `streamlit run app.py`.
* `requirements.txt` and a `README.md` with clear install and run instructions.
* The 3 sample datasets from different domains, proving the app is general.
* `DESIGN\\\_NOTES.md` explaining the architecture and the reason for each design choice.
* Basic tests for the data loader and the ML module.
* `reports/ai\\\_use\\\_report.md` as a template that I will fill in (see section 7).

## 7\. AI-use tracking (important)

My course requires an AI-use report containing: the significant prompts, the LLM used, the generated outputs, what I kept or changed, problems encountered, and how I verified the results.

Create `reports/ai\\\_use\\\_report.md` with a table template:

|#|Prompt|LLM used|Output summary|Kept / Changed|Problems|How I verified|
|-|-|-|-|-|-|-|

## 8\. Working process

1. **Before coding**, show me your plan and wait for my approval.
2. Build one module at a time. After each one, stop and give me a short plain-language explanation of what it does and how to test it.
3. Do not change files outside the module we are working on without asking.
4. When I ask for a change, explain what you changed and why.

\---

## Notes for me (not for the agent)

* Save every significant prompt and answer as I go, for the AI-use report.
* After each module, ask the agent to explain the code line by line, then try modifying something myself.
* Test with at least 3 very different datasets and take screenshots for `reports/evidence/`.
* Before submitting: delete the virtual environment, install from `requirements.txt`, and run the app from scratch to confirm the README works.
* Live demo: be ready to open `charts.py`, `ml.py` etc. and make a small change on request.

**. Self-anneal when things break**

* Read error message and stack trace
* Fix the script and test it again (unless it uses paid tokens/credits/etc—in which case you check w user first)
* Update the directive with what you learned (API limits, timing, edge cases)
* Example: you hit an API rate limit → you then look into API → find a batch endpoint that would fix → rewrite script to accommodate → test → update directive.

## Self-annealing loop

Errors are learning opportunities. When something breaks:

1. Fix it
2. Update the tool
3. Test tool, make sure it works
4. Update directive to include new flow
5. System is now stronger

