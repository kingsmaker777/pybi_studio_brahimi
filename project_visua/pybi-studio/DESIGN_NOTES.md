# DESIGN_NOTES.md — Architecture & Design Decisions

## Overview

PyBI Studio follows a strict two-layer architecture:

```
pages/  ← UI only (Streamlit widgets, layout, display)
src/    ← Logic only (pandas, Plotly, scikit-learn)
```

This separation means:
- Each `pages/` file is short and readable — just UI glue.
- Each `src/` module can be tested without Streamlit running.
- Swapping the UI framework later would only require rewriting `pages/`.

---

## Module design decisions

### `src/data_loader.py`
- **Why auto-detect types?** The user loads any CSV. We need to know which columns are numeric, categorical, or datetime to give sensible defaults in every other module.
- **Why try datetime parsing separately?** pandas `read_csv` often reads dates as strings. We try `pd.to_datetime` column by column so we don't miss date columns.
- **Why return a plain dict of metadata?** Dicts are easy to pass around, inspect, and display without coupling modules together.

### `src/quality.py`
- **Why IQR for outliers?** It is a simple, distribution-free method that works for any numeric column without knowing the data shape in advance.
- **Why offer fill/drop for missing values?** Some datasets have few nulls (safe to drop), others have many (better to fill with median/mode). Giving the user the choice avoids data loss.

### `src/charts.py`
- **Why Plotly?** Interactive (zoom, hover, tooltips) out of the box, exports to standalone HTML, and integrates natively with Streamlit.
- **Why a "Suggest charts" function?** Beginners don't know which chart fits which data. The suggestion rules are simple (categorical × numeric → bar, two numerics → scatter, etc.) and easy to explain.

### `src/filters.py`
- **Why separate from charts?** Filters are reused on both the Charts page and the Dashboard page. Keeping them in one place avoids duplication.

### `src/dashboard.py`
- **Why HTML export?** A standalone HTML file needs no server — the user can share it by email or attach it to a report.
- **Why JSON for layout?** JSON is human-readable and editable, so the user can inspect or tweak the saved layout outside the app.

### `src/ml.py`
- **Why auto-detect classification vs regression?** The target column type (categorical/numeric) is a reliable signal. This saves the beginner from having to understand the distinction.
- **Why plain-language explanations?** The audience is non-programmers. Raw metrics alone are not actionable without context.

---

## Key principle throughout
> **No hardcoded column names.** Every function accepts column names as parameters. This is the single most important rule for a general-purpose BI tool.
