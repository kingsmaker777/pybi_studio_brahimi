"""
src/utils.py — Small shared helpers used across multiple modules.

Why this file exists:
  Avoids copying the same tiny utility functions into every module.
"""

import streamlit as st
import pandas as pd


def get_dataframe() -> pd.DataFrame | None:
    """
    Retrieve the shared DataFrame from Streamlit session state.

    All pages store the loaded dataset in st.session_state["df"] so that
    uploading once on the Load Data page makes the data available everywhere.

    Returns None if no data has been loaded yet, so callers can show a
    friendly message instead of crashing.
    """
    return st.session_state.get("df", None)


def set_dataframe(df: pd.DataFrame) -> None:
    """
    Store a DataFrame in Streamlit session state under the key "df".

    Also clears any cached column-type info so it is re-detected on the
    next access (important after the user fixes column types in Data Quality).
    """
    st.session_state["df"] = df
    # Clear derived state so other pages re-compute it
    st.session_state.pop("col_types", None)


def get_col_types() -> dict | None:
    """
    Retrieve cached column-type information from session state.
    Returns None if not yet computed.
    """
    return st.session_state.get("col_types", None)


def set_col_types(col_types: dict) -> None:
    """Store column-type information in session state."""
    st.session_state["col_types"] = col_types


def require_data() -> bool:
    """
    Show a standard 'please load data first' warning and return False
    if no DataFrame is in session state. Returns True when data exists.

    Usage in a page:
        if not require_data():
            st.stop()
    """
    if get_dataframe() is None:
        st.warning(
            "⚠️ No dataset loaded yet.  "
            "Go to **📂 Load Data** in the sidebar and upload a file first."
        )
        return False
    return True


def format_number(value: float, decimals: int = 2) -> str:
    """
    Format a number for display: use commas for thousands, fixed decimals.

    Example: format_number(1234567.891) → "1,234,567.89"
    """
    return f"{value:,.{decimals}f}"
