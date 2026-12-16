# PyBI Studio

A Python-based Business Intelligence tool for exploring datasets, building interactive visualizations, and running simple machine learning — no programming required.

---

## Requirements

- Python 3.10 or higher
- pip

---

## Installation

```bash
# 1. Clone or download the project
cd pybi-studio

# 2. Create a virtual environment (recommended)
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Running the app

```bash
streamlit run app.py
```

The app opens automatically in your browser at `http://localhost:8501`.

---

## Pages

| Page | What it does |
|------|-------------|
| Load Data | Upload a CSV or Excel file and preview it |
| Data Quality | Find and fix missing values, duplicates, outliers |
| Charts | Build interactive charts with filters and KPI cards |
| Dashboard | Combine charts into a page, export to HTML |
| Machine Learning | Train and evaluate simple ML models |

---

## Sample datasets

Three sample files are included in `data/samples/`:

| File | Domain |
|------|--------|
| `business_sales.csv` | Sales transactions |
| `education_students.csv` | Student performance records |
| `engineering_sensors.csv` | Industrial sensor readings |

Upload any of these on the **Load Data** page to explore the app without your own data.

---

## Project structure

```
pybi-studio/
├── app.py              # Streamlit entry point
├── requirements.txt
├── README.md
├── DESIGN_NOTES.md
├── AGENTS.md
├── src/                # All business logic
├── pages/              # Streamlit page screens
├── data/samples/       # Sample datasets
├── exports/            # Generated HTML dashboards
├── tests/              # Automated tests
└── reports/            # Submission documents
```

---

## Running tests

```bash
python -m pytest tests/ -v
```
