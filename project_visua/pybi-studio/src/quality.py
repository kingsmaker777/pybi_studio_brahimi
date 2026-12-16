"""
src/quality.py — Detect and fix data quality issues.

Covers: missing values, duplicate rows, outliers (IQR method),
and column type casting.

Why this module exists:
  Real-world datasets are messy. Before building charts or running ML
  the user needs a simple way to find and fix problems without writing code.
"""

import pandas as pd
import numpy as np


# ── Missing values ────────────────────────────────────────────────────────────

def missing_value_report(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return a summary DataFrame of missing values per column.

    Columns in the result:
      Column, Missing Count, Missing %, Data Type

    Only includes columns that have at least one missing value.
    Returns an empty DataFrame if the data is complete.
    """
    total = len(df)
    records = []
    for col in df.columns:
        n_missing = int(df[col].isna().sum())
        if n_missing > 0:
            records.append({
                "Column": col,
                "Missing Count": n_missing,
                "Missing %": round(100 * n_missing / total, 1),
                "Data Type": str(df[col].dtype),
            })
    return pd.DataFrame(records)


def fill_missing(df: pd.DataFrame, column: str, strategy: str) -> pd.DataFrame:
    """
    Fill missing values in one column using the chosen strategy.

    Parameters
    ----------
    df       : DataFrame to modify (a copy is returned; original is not changed)
    column   : name of the column to fill
    strategy : one of "mean", "median", "mode", "zero", "empty string"

    Returns
    -------
    A new DataFrame with missing values filled.

    Raises
    ------
    ValueError if the strategy is unknown or incompatible with the column type.
    """
    df = df.copy()  # never modify the caller's DataFrame in place

    if strategy == "mean":
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(f"Cannot use 'mean' on non-numeric column '{column}'.")
        df[column] = df[column].fillna(df[column].mean())

    elif strategy == "median":
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(f"Cannot use 'median' on non-numeric column '{column}'.")
        df[column] = df[column].fillna(df[column].median())

    elif strategy == "mode":
        mode_val = df[column].mode()
        if mode_val.empty:
            raise ValueError(f"Cannot compute mode for column '{column}' — all values are missing.")
        df[column] = df[column].fillna(mode_val.iloc[0])

    elif strategy == "zero":
        df[column] = df[column].fillna(0)

    elif strategy == "empty string":
        df[column] = df[column].fillna("")

    else:
        raise ValueError(f"Unknown fill strategy: '{strategy}'.")

    return df


def drop_missing_rows(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """
    Drop rows that have a missing value in any of the given columns.

    Parameters
    ----------
    df      : source DataFrame
    columns : list of column names to check

    Returns a new DataFrame with the affected rows removed.
    """
    return df.dropna(subset=columns).reset_index(drop=True)


# ── Duplicates ────────────────────────────────────────────────────────────────

def duplicate_report(df: pd.DataFrame) -> dict:
    """
    Count and return duplicate rows.

    Returns a dict with:
      "count"     → number of duplicate rows (excluding the first occurrence)
      "examples"  → DataFrame of up to 10 duplicate rows for preview
    """
    mask = df.duplicated(keep="first")
    return {
        "count": int(mask.sum()),
        "examples": df[mask].head(10),
    }


def drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove duplicate rows, keeping the first occurrence of each.

    Returns a new DataFrame with duplicates removed.
    """
    return df.drop_duplicates(keep="first").reset_index(drop=True)


# ── Outliers ──────────────────────────────────────────────────────────────────

def outlier_report(df: pd.DataFrame, numeric_cols: list[str]) -> pd.DataFrame:
    """
    Detect outliers in numeric columns using the IQR (interquartile range) method.

    Why IQR?
      It is distribution-free — it works for any numeric column without
      assuming the data is normally distributed. Easy to explain:
      anything below Q1 - 1.5×IQR or above Q3 + 1.5×IQR is an outlier.

    Parameters
    ----------
    df           : source DataFrame
    numeric_cols : list of numeric column names to check

    Returns a DataFrame with columns:
      Column, Q1, Q3, IQR, Lower Fence, Upper Fence, Outlier Count, Outlier %
    """
    records = []
    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) < 4:
            # Need at least 4 values for IQR to be meaningful
            continue
        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        n_out = int(((series < lower) | (series > upper)).sum())
        records.append({
            "Column": col,
            "Q1": round(q1, 3),
            "Q3": round(q3, 3),
            "IQR": round(iqr, 3),
            "Lower Fence": round(lower, 3),
            "Upper Fence": round(upper, 3),
            "Outlier Count": n_out,
            "Outlier %": round(100 * n_out / len(series), 1),
        })
    return pd.DataFrame(records)


def get_outlier_rows(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """
    Return the rows that contain outliers in the given column.

    Uses the same IQR fences as outlier_report().
    """
    series = df[column].dropna()
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    mask = (df[column] < lower) | (df[column] > upper)
    return df[mask]


def drop_outlier_rows(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """
    Remove rows whose value in `column` falls outside the IQR fences.

    Returns a new DataFrame with outlier rows removed.
    """
    series = df[column].dropna()
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    mask = (df[column] >= lower) & (df[column] <= upper)
    return df[mask].reset_index(drop=True)


# ── Type casting ──────────────────────────────────────────────────────────────

def cast_column(df: pd.DataFrame, column: str, target_type: str) -> pd.DataFrame:
    """
    Change the data type of a column.

    Parameters
    ----------
    df          : source DataFrame
    column      : column to cast
    target_type : one of "numeric", "text", "datetime"

    Returns a new DataFrame with the column recast.
    Values that cannot be converted become NaN / NaT.
    """
    df = df.copy()

    if target_type == "numeric":
        df[column] = pd.to_numeric(df[column], errors="coerce")

    elif target_type == "text":
        df[column] = df[column].astype(str)

    elif target_type == "datetime":
        df[column] = pd.to_datetime(df[column], errors="coerce", format="mixed")

    else:
        raise ValueError(f"Unknown target type: '{target_type}'. Use numeric, text, or datetime.")

    return df
