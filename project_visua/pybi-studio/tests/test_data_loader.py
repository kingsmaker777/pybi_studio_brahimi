"""
tests/test_data_loader.py — Unit tests for src/data_loader.py

Run with:  python -m pytest tests/ -v
"""

import io
import sys
from pathlib import Path
import pandas as pd
import pytest

# Allow importing from the project root
sys.path.insert(0, str(Path(__file__).parent.parent))
from src import data_loader


# ── Helpers ───────────────────────────────────────────────────────────────────

def make_csv_file(content: str, filename: str = "test.csv"):
    """Create a fake Streamlit-style uploaded file from a string."""
    buf = io.BytesIO(content.encode())
    buf.name = filename
    return buf


# ── load_file ─────────────────────────────────────────────────────────────────

def test_load_csv_returns_dataframe():
    """A valid CSV should load into a DataFrame without errors."""
    csv = "Name,Score\nAlice,90\nBob,85\n"
    df = data_loader.load_file(make_csv_file(csv))
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert list(df.columns) == ["Name", "Score"]


def test_load_csv_index_reset():
    """The returned DataFrame index should start at 0."""
    csv = "A,B\n1,2\n3,4\n"
    df = data_loader.load_file(make_csv_file(csv))
    assert list(df.index) == [0, 1]


def test_load_unsupported_extension_raises():
    """Uploading a .txt file should raise ValueError."""
    buf = make_csv_file("hello", filename="data.txt")
    with pytest.raises(ValueError, match="Unsupported file type"):
        data_loader.load_file(buf)


def test_load_empty_csv_raises():
    """An empty CSV should raise ValueError."""
    buf = make_csv_file("", filename="empty.csv")
    with pytest.raises(ValueError):
        data_loader.load_file(buf)


def test_load_single_column_raises():
    """A CSV with only one column should raise ValueError."""
    csv = "OnlyColumn\n1\n2\n"
    with pytest.raises(ValueError, match="at least 2 columns"):
        data_loader.load_file(make_csv_file(csv))


# ── detect_column_types ───────────────────────────────────────────────────────

def test_detect_numeric_columns():
    """Integer and float columns should be classified as numeric."""
    df = pd.DataFrame({"A": [1, 2, 3], "B": [1.1, 2.2, 3.3], "C": ["x", "y", "z"]})
    types = data_loader.detect_column_types(df)
    assert "A" in types["numeric"]
    assert "B" in types["numeric"]
    assert "C" not in types["numeric"]


def test_detect_categorical_columns():
    """String columns should be classified as categorical."""
    df = pd.DataFrame({"Name": ["Alice", "Bob"], "Score": [90, 85]})
    types = data_loader.detect_column_types(df)
    assert "Name" in types["categorical"]
    assert "Score" in types["numeric"]


def test_detect_datetime_columns():
    """A column of ISO date strings should be classified as datetime."""
    df = pd.DataFrame({
        "Date": ["2024-01-01", "2024-01-02", "2024-01-03"],
        "Value": [10, 20, 30],
    })
    types = data_loader.detect_column_types(df)
    assert "Date" in types["datetime"]


def test_all_columns_listed():
    """The 'all' key should contain every column in original order."""
    df = pd.DataFrame({"X": [1], "Y": ["a"], "Z": [3.14]})
    types = data_loader.detect_column_types(df)
    assert types["all"] == ["X", "Y", "Z"]


# ── get_summary ───────────────────────────────────────────────────────────────

def test_get_summary_counts():
    """get_summary should count rows, columns, and types correctly."""
    df = pd.DataFrame({
        "Date": pd.to_datetime(["2024-01-01", "2024-01-02"]),
        "Value": [10, 20],
        "Label": ["A", "B"],
    })
    types = data_loader.detect_column_types(df)
    summary = data_loader.get_summary(df, types)
    assert summary["rows"] == 2
    assert summary["columns"] == 3
    assert summary["numeric_count"] == 1
    assert summary["categorical_count"] == 1
    assert summary["datetime_count"] == 1
