"""
tests/test_ml.py — Unit tests for src/ml.py

Run with:  python -m pytest tests/ -v
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from src import ml


# ── Fixtures — small synthetic datasets ───────────────────────────────────────

def make_classification_df(n: int = 60) -> pd.DataFrame:
    """Create a simple binary-classification dataset."""
    rng = np.random.default_rng(0)
    return pd.DataFrame({
        "feature_a": rng.normal(0, 1, n),
        "feature_b": rng.normal(5, 2, n),
        "feature_c": rng.choice(["X", "Y", "Z"], n),
        "label":     rng.choice(["pass", "fail"], n),
    })


def make_regression_df(n: int = 60) -> pd.DataFrame:
    """Create a simple regression dataset where target = 2*A + noise."""
    rng = np.random.default_rng(1)
    a = rng.normal(10, 3, n)
    return pd.DataFrame({
        "feature_a": a,
        "feature_b": rng.normal(0, 1, n),
        "target":    2 * a + rng.normal(0, 1, n),
    })


# ── detect_task ───────────────────────────────────────────────────────────────

def test_detect_task_classification_string():
    """A string target column should always be classification."""
    df = make_classification_df()
    assert ml.detect_task(df, "label") == "classification"


def test_detect_task_classification_binary_int():
    """A 0/1 integer column (≤10 unique values) should be classification."""
    df = pd.DataFrame({"x": range(50), "y": [0, 1] * 25})
    assert ml.detect_task(df, "y") == "classification"


def test_detect_task_regression_continuous():
    """A continuous numeric column (>10 unique values) should be regression."""
    df = make_regression_df()
    assert ml.detect_task(df, "target") == "regression"


# ── prepare_data ──────────────────────────────────────────────────────────────

def test_prepare_data_shapes():
    """Train/test splits should contain 80% / 20% of rows."""
    df = make_classification_df(100)
    X_tr, X_te, y_tr, y_te, _ = ml.prepare_data(df, "label", ["feature_a", "feature_b"])
    assert len(X_tr) == 80
    assert len(X_te) == 20


def test_prepare_data_no_nans_in_features():
    """After preparation, X should contain no NaN values."""
    df = make_classification_df()
    # Inject some NaNs
    df.loc[0, "feature_a"] = np.nan
    df.loc[5, "feature_b"] = np.nan
    X_tr, X_te, _, _, _ = ml.prepare_data(df, "label", ["feature_a", "feature_b"])
    assert X_tr.isna().sum().sum() == 0
    assert X_te.isna().sum().sum() == 0


def test_prepare_data_categorical_features_encoded():
    """Categorical feature columns should be converted to integers."""
    df = make_classification_df()
    X_tr, _, _, _, _ = ml.prepare_data(df, "label", ["feature_c"])
    assert pd.api.types.is_numeric_dtype(X_tr["feature_c"])


def test_prepare_data_too_few_rows_raises():
    """Fewer than MIN_ROWS rows should raise ValueError."""
    df = make_classification_df(5)
    with pytest.raises(ValueError, match="Not enough data"):
        ml.prepare_data(df, "label", ["feature_a"])


def test_prepare_data_empty_features_raises():
    """An empty feature list should raise ValueError."""
    df = make_classification_df()
    with pytest.raises(ValueError, match="at least one feature"):
        ml.prepare_data(df, "label", [])


# ── train_all_models ──────────────────────────────────────────────────────────

def test_train_classification_returns_three_results():
    """Training on a classification task should return 3 model results."""
    df = make_classification_df(80)
    X_tr, X_te, y_tr, y_te, _ = ml.prepare_data(df, "label", ["feature_a", "feature_b"])
    results = ml.train_all_models("classification", X_tr, X_te, y_tr, y_te)
    assert len(results) == 3


def test_train_regression_returns_three_results():
    """Training on a regression task should return 3 model results."""
    df = make_regression_df(80)
    X_tr, X_te, y_tr, y_te, _ = ml.prepare_data(df, "target", ["feature_a", "feature_b"])
    results = ml.train_all_models("regression", X_tr, X_te, y_tr, y_te)
    assert len(results) == 3


def test_results_sorted_best_first():
    """Results should be sorted descending by primary metric."""
    df = make_classification_df(80)
    X_tr, X_te, y_tr, y_te, _ = ml.prepare_data(df, "label", ["feature_a", "feature_b"])
    results = ml.train_all_models("classification", X_tr, X_te, y_tr, y_te)
    scores = [r["primary_metric"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_classification_metrics_in_range():
    """Accuracy should be between 0 and 1."""
    df = make_classification_df(80)
    X_tr, X_te, y_tr, y_te, _ = ml.prepare_data(df, "label", ["feature_a", "feature_b"])
    results = ml.train_all_models("classification", X_tr, X_te, y_tr, y_te)
    for r in results:
        assert 0.0 <= r["metrics"]["accuracy"] <= 1.0


def test_regression_metrics_present():
    """Each regression result should contain 'r2' and 'mae' keys."""
    df = make_regression_df(80)
    X_tr, X_te, y_tr, y_te, _ = ml.prepare_data(df, "target", ["feature_a"])
    results = ml.train_all_models("regression", X_tr, X_te, y_tr, y_te)
    for r in results:
        assert "r2" in r["metrics"]
        assert "mae" in r["metrics"]
        assert r["metrics"]["mae"] >= 0


# ── get_feature_importance ────────────────────────────────────────────────────

def test_feature_importance_sums_to_one():
    """Normalised feature importances from a tree model should sum to ~1."""
    df = make_regression_df(80)
    X_tr, X_te, y_tr, y_te, _ = ml.prepare_data(df, "target", ["feature_a", "feature_b"])
    results = ml.train_all_models("regression", X_tr, X_te, y_tr, y_te)
    # Random Forest always has feature_importances_
    rf_result = next(r for r in results if "Forest" in r["model_name"])
    imp = ml.get_feature_importance(rf_result["model"], ["feature_a", "feature_b"])
    assert abs(imp["Importance"].sum() - 1.0) < 0.01


def test_feature_importance_correct_columns():
    """Feature importance DataFrame should use the supplied column names."""
    df = make_classification_df(80)
    X_tr, X_te, y_tr, y_te, _ = ml.prepare_data(df, "label", ["feature_a", "feature_b"])
    results = ml.train_all_models("classification", X_tr, X_te, y_tr, y_te)
    rf_result = next(r for r in results if "Forest" in r["model_name"])
    imp = ml.get_feature_importance(rf_result["model"], ["feature_a", "feature_b"])
    assert set(imp["Feature"].tolist()) == {"feature_a", "feature_b"}


# ── explain_results ───────────────────────────────────────────────────────────

def test_explain_results_returns_string():
    """explain_results should always return a non-empty string."""
    df = make_classification_df(80)
    X_tr, X_te, y_tr, y_te, _ = ml.prepare_data(df, "label", ["feature_a", "feature_b"])
    results = ml.train_all_models("classification", X_tr, X_te, y_tr, y_te)
    imp = ml.get_feature_importance(results[0]["model"], ["feature_a", "feature_b"])
    text = ml.explain_results("classification", results[0], imp)
    assert isinstance(text, str) and len(text) > 0


def test_confusion_matrix_matches_all_classes_when_test_missing_class():
    """Confusion matrix dimensions should match full class labels even if y_test lacks some."""
    X_tr = pd.DataFrame({"x": [0.1, 0.2, 0.3, 1.1, 1.2, 1.3, 2.1, 2.2, 2.3] * 3})
    y_tr = np.array([0, 0, 0, 1, 1, 1, 2, 2, 2] * 3)
    # Test set only has class 0
    X_te = pd.DataFrame({"x": [0.1, 0.2, 0.15]})
    y_te = np.array([0, 0, 0])
    results = ml.train_all_models("classification", X_tr, X_te, y_tr, y_te)
    for r in results:
        cm = r["metrics"]["confusion_matrix"]
        labels = r["metrics"]["labels"]
        assert len(cm) == 3
        assert len(cm[0]) == 3
        assert labels == [0, 1, 2]


def test_single_class_training_raises():
    """Training classification with only one class should raise a clear ValueError."""
    df = pd.DataFrame({"x": range(30), "y": ["only_one"] * 30})
    X_tr, X_te, y_tr, y_te, _ = ml.prepare_data(df, "y", ["x"])
    with pytest.raises(ValueError, match="at least 2 different classes"):
        ml.train_all_models("classification", X_tr, X_te, y_tr, y_te)
