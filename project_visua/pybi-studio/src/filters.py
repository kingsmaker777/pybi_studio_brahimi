"""
src/filters.py — Category and numeric range filters, plus KPI calculations.

Why this module exists:
  Filters are used on both the Charts page and the Dashboard page.
  Keeping the logic here avoids duplicating it in two places.
"""

import pandas as pd


# ── Filtering ─────────────────────────────────────────────────────────────────

def apply_category_filter(
    df: pd.DataFrame, column: str, selected_values: list
) -> pd.DataFrame:
    """
    Keep only rows where `column` value is in `selected_values`.

    Parameters
    ----------
    df              : source DataFrame
    column          : categorical column to filter on
    selected_values : list of values to keep (empty list → keep all)

    Returns a filtered DataFrame (or the original if nothing is selected).
    """
    if not selected_values:
        return df
    return df[df[column].isin(selected_values)].reset_index(drop=True)


def apply_numeric_range_filter(
    df: pd.DataFrame, column: str, low: float, high: float
) -> pd.DataFrame:
    """
    Keep only rows where `column` value is between `low` and `high` (inclusive).

    Parameters
    ----------
    df     : source DataFrame
    column : numeric column to filter on
    low    : minimum value (inclusive)
    high   : maximum value (inclusive)

    Returns a filtered DataFrame.
    """
    mask = (df[column] >= low) & (df[column] <= high)
    return df[mask].reset_index(drop=True)


def apply_all_filters(
    df: pd.DataFrame,
    category_filters: dict,
    range_filters: dict,
) -> pd.DataFrame:
    """
    Apply a collection of category and range filters in one call.

    Parameters
    ----------
    df                : source DataFrame
    category_filters  : {column_name: [selected_values, ...]}
    range_filters     : {column_name: (low, high)}

    Returns the filtered DataFrame.
    """
    for col, values in category_filters.items():
        if values:
            df = apply_category_filter(df, col, values)
    for col, (low, high) in range_filters.items():
        df = apply_numeric_range_filter(df, col, low, high)
    return df


# ── KPI calculations ──────────────────────────────────────────────────────────

AGGREGATIONS = ["sum", "mean", "count", "min", "max"]


def compute_kpi(df: pd.DataFrame, column: str, aggregation: str) -> float | int:
    """
    Compute a single KPI value for a numeric column.

    Parameters
    ----------
    df          : (filtered) DataFrame
    column      : numeric column to aggregate
    aggregation : one of "sum", "mean", "count", "min", "max"

    Returns the scalar result.

    Raises
    ------
    ValueError for unknown aggregation names.
    """
    series = df[column].dropna()

    if aggregation == "sum":
        return float(series.sum())
    elif aggregation == "mean":
        return float(series.mean()) if len(series) > 0 else 0.0
    elif aggregation == "count":
        return int(series.count())
    elif aggregation == "min":
        return float(series.min()) if len(series) > 0 else 0.0
    elif aggregation == "max":
        return float(series.max()) if len(series) > 0 else 0.0
    else:
        raise ValueError(
            f"Unknown aggregation '{aggregation}'. "
            f"Choose from: {', '.join(AGGREGATIONS)}."
        )


def compute_kpi_cards(df: pd.DataFrame, kpi_specs: list[dict]) -> list[dict]:
    """
    Compute multiple KPI cards at once.

    Parameters
    ----------
    df        : (filtered) DataFrame
    kpi_specs : list of dicts, each with keys "column" and "aggregation"

    Returns a list of dicts with keys:
      "label"  → e.g. "Sum of Revenue"
      "value"  → the computed scalar
    """
    results = []
    for spec in kpi_specs:
        col = spec["column"]
        agg = spec["aggregation"]
        value = compute_kpi(df, col, agg)
        results.append({
            "label": f"{agg.capitalize()} of {col}",
            "value": value,
        })
    return results
