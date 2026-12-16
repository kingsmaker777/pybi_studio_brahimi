"""
src/data_loader.py — Load CSV/Excel files and detect column types.

Why this module exists:
  Every other module (quality, charts, ML) needs to know what kind of
  data each column holds. We detect types once here and pass the result
  around so we never repeat the detection logic.
"""

import pandas as pd
from pathlib import Path


# ── Supported file extensions ─────────────────────────────────────────────────
SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls"}


def load_file(uploaded_file) -> pd.DataFrame:
    """
    Read a CSV or Excel file uploaded via Streamlit and return a DataFrame.

    Parameters
    ----------
    uploaded_file : Streamlit UploadedFile
        The file object from st.file_uploader.

    Returns
    -------
    pd.DataFrame
        The loaded data.

    Raises
    ------
    ValueError
        If the file is empty or has an unsupported extension.
    """
    # Get the file extension from the original filename
    ext = Path(uploaded_file.name).suffix.lower()

    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type: '{ext}'. "
            f"Please upload a CSV (.csv) or Excel (.xlsx / .xls) file."
        )

    if ext == ".csv":
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    if df.empty:
        raise ValueError("The uploaded file is empty. Please upload a file with data.")

    if len(df.columns) < 2:
        raise ValueError(
            "The file must have at least 2 columns to be useful in PyBI Studio."
        )

    # Reset index so it starts at 0 regardless of the source file
    df = df.reset_index(drop=True)

    return df


def detect_column_types(df: pd.DataFrame) -> dict:
    """
    Classify every column into one of three categories: numeric, categorical,
    or datetime.

    Why we do this:
      Knowing column types lets every other module (charts, ML, quality) make
      sensible automatic choices without hardcoding column names.

    Parameters
    ----------
    df : pd.DataFrame

    Returns
    -------
    dict with keys:
      "numeric"      → list of column names that hold numbers
      "categorical"  → list of column names that hold text/categories
      "datetime"     → list of column names that hold dates/times
      "all"          → list of all column names in original order
    """
    numeric_cols = []
    categorical_cols = []
    datetime_cols = []

    for col in df.columns:
        # --- Check numeric first (pandas already knows) ---
        if pd.api.types.is_numeric_dtype(df[col]):
            numeric_cols.append(col)

        # --- Check datetime ---
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            datetime_cols.append(col)

        # --- Try to parse as datetime if stored as a string-like type ---
        # In pandas 2.2+ on Python 3.13 string columns may have dtype 'str'
        # (pd.StringDtype) instead of classic 'object', so we check both.
        elif df[col].dtype == object or isinstance(df[col].dtype, pd.StringDtype):
            converted = _try_parse_datetime(df[col])
            if converted is not None:
                datetime_cols.append(col)
            else:
                categorical_cols.append(col)

        else:
            # Catch-all: treat anything else as categorical
            categorical_cols.append(col)

    return {
        "numeric": numeric_cols,
        "categorical": categorical_cols,
        "datetime": datetime_cols,
        "all": list(df.columns),
    }


def _try_parse_datetime(series: pd.Series) -> pd.Series | None:
    """
    Attempt to parse a string Series as datetime.

    Returns the converted Series if successful, or None if it fails.

    Why a separate helper:
      pd.to_datetime raises or returns garbage on non-date strings.
      Wrapping the attempt here keeps detect_column_types clean.
    """
    try:
        converted = pd.to_datetime(series, errors="coerce", format="mixed")
        # Require at least 80 % of values to parse successfully
        # (a column of codes like "A100" might partially parse)
        success_rate = converted.notna().mean()
        if success_rate >= 0.8:
            return converted
        return None
    except Exception:
        return None


def get_summary(df: pd.DataFrame, col_types: dict) -> dict:
    """
    Build a plain summary dict for display on the Load Data page.

    Parameters
    ----------
    df        : the loaded DataFrame
    col_types : output of detect_column_types()

    Returns
    -------
    dict with display-ready summary values.
    """
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "numeric_count": len(col_types["numeric"]),
        "categorical_count": len(col_types["categorical"]),
        "datetime_count": len(col_types["datetime"]),
        "memory_kb": round(df.memory_usage(deep=True).sum() / 1024, 1),
    }
