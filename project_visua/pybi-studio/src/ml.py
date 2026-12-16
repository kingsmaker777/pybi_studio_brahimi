"""
src/ml.py — Train simple ML models and explain results in plain language.

Design decisions:
  - Auto-detect classification vs regression from the target column type.
  - Train three models so the user can compare, not just one.
  - Show plain-language explanations alongside raw metrics because the
    audience is non-programmers.
  - Require a minimum number of rows so the results are meaningful.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import (
    accuracy_score, confusion_matrix,
    r2_score, mean_absolute_error,
)


# ── Constants ─────────────────────────────────────────────────────────────────

MIN_ROWS       = 20   # minimum rows needed to train meaningfully
TEST_SIZE      = 0.2  # 20 % of data held out for testing
RANDOM_STATE   = 42   # fixed seed so results are reproducible


# ── Auto-detect task type ─────────────────────────────────────────────────────

def detect_task(df: pd.DataFrame, target_col: str) -> str:
    """
    Decide whether this is a classification or regression problem.

    Rule:
      - Numeric target with more than 10 unique values → regression
      - Anything else (categorical, boolean, few unique ints) → classification

    Why this rule?
      A numeric column with many distinct values (e.g. house price) is
      almost certainly continuous. Few unique values (e.g. 0/1 pass/fail)
      are labels even if stored as integers.

    Returns "classification" or "regression".
    """
    series = df[target_col].dropna()
    if pd.api.types.is_numeric_dtype(series) and series.nunique() > 10:
        return "regression"
    return "classification"


# ── Data preparation ──────────────────────────────────────────────────────────

def prepare_data(
    df: pd.DataFrame,
    target_col: str,
    feature_cols: list[str],
) -> tuple:
    """
    Prepare X (features) and y (target) for scikit-learn.

    Steps:
      1. Drop rows where target is missing.
      2. Encode categorical features with label encoding (simple & explainable).
      3. Fill remaining numeric NaNs with column median.
      4. Encode the target if it is categorical.

    Returns
    -------
    X_train, X_test, y_train, y_test, label_encoder_or_None
    The label encoder is returned so we can decode predictions later.

    Raises
    ------
    ValueError if there are too few rows or the feature list is empty.
    """
    if len(feature_cols) == 0:
        raise ValueError("Please select at least one feature column.")

    # Drop rows where target is missing
    df_clean = df.dropna(subset=[target_col]).copy()

    if len(df_clean) < MIN_ROWS:
        raise ValueError(
            f"Not enough data: need at least {MIN_ROWS} rows with a non-missing target, "
            f"but only {len(df_clean)} are available."
        )

    X = df_clean[feature_cols].copy()
    y = df_clean[target_col].copy()

    # Encode categorical feature columns
    for col in X.columns:
        if not pd.api.types.is_numeric_dtype(X[col]):
            le = LabelEncoder()
            X[col] = le.fit_transform(X[col].astype(str))

    # Fill any remaining NaNs in features with column median
    X = X.fillna(X.median(numeric_only=True))

    # Encode categorical target
    label_encoder = None
    if not pd.api.types.is_numeric_dtype(y):
        label_encoder = LabelEncoder()
        y = label_encoder.fit_transform(y.astype(str))

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE
    )
    return X_train, X_test, y_train, y_test, label_encoder


# ── Model training ────────────────────────────────────────────────────────────

def get_models(task: str) -> dict:
    """
    Return a dict of {model_name: unfitted_model} for the given task.

    Why these three?
      - Logistic/Linear Regression: simple baseline, easy to explain.
      - Decision Tree: rule-based, can be visualised as a flowchart.
      - Random Forest: usually the most accurate of the three.
    """
    if task == "classification":
        return {
            "Logistic Regression": LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
            "Decision Tree":       DecisionTreeClassifier(max_depth=5, random_state=RANDOM_STATE),
            "Random Forest":       RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE),
        }
    else:
        return {
            "Linear Regression": LinearRegression(),
            "Decision Tree":     DecisionTreeRegressor(max_depth=5, random_state=RANDOM_STATE),
            "Random Forest":     RandomForestRegressor(n_estimators=100, random_state=RANDOM_STATE),
        }


def train_all_models(
    task: str,
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train,
    y_test,
) -> list[dict]:
    """
    Train every model for the task and collect their metrics.

    Returns a list of result dicts, one per model, sorted best → worst
    by the primary metric (accuracy for classification, R² for regression).

    Each dict contains:
      model_name, model (fitted), metrics (dict), primary_metric (float)
    """
    models   = get_models(task)
    results  = []
    labels   = None

    if task == "classification":
        if len(np.unique(y_train)) < 2:
            raise ValueError(
                "Classification needs at least 2 different classes in the training data."
            )
        labels = sorted(
            np.unique(np.concatenate([np.asarray(y_train), np.asarray(y_test)])).tolist()
        )

    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        metrics = compute_metrics(task, y_test, y_pred, labels=labels)
        primary = metrics.get("accuracy", metrics.get("r2", 0))
        results.append({
            "model_name":     name,
            "model":          model,
            "metrics":        metrics,
            "primary_metric": primary,
            "y_pred":         y_pred,
            "y_test":         y_test,
        })

    # Sort best first
    results.sort(key=lambda r: r["primary_metric"], reverse=True)
    return results


# ── Metrics ───────────────────────────────────────────────────────────────────

def compute_metrics(task: str, y_test, y_pred, labels: list | None = None) -> dict:
    """
    Compute evaluation metrics appropriate for the task.

    Classification → accuracy (float), confusion_matrix (2-D array), labels (list)
    Regression     → r2 (float), mae (float)
    """
    if task == "classification":
        if labels is None:
            labels = sorted(
                np.unique(np.concatenate([np.asarray(y_test), np.asarray(y_pred)])).tolist()
            )
        return {
            "accuracy":         round(float(accuracy_score(y_test, y_pred)), 4),
            "confusion_matrix": confusion_matrix(y_test, y_pred, labels=labels).tolist(),
            "labels":           [x.item() if hasattr(x, "item") else x for x in labels],
        }
    else:
        return {
            "r2":  round(float(r2_score(y_test, y_pred)), 4),
            "mae": round(float(mean_absolute_error(y_test, y_pred)), 4),
        }


# ── Feature importance ────────────────────────────────────────────────────────

def get_feature_importance(model, feature_cols: list[str]) -> pd.DataFrame:
    """
    Extract feature importances from a trained model (if available).

    Tree-based models have .feature_importances_.
    Linear models use the absolute value of their coefficients.

    Returns a DataFrame sorted by importance descending, or an empty
    DataFrame if the model type is not supported.
    """
    importance = None

    if hasattr(model, "feature_importances_"):
        importance = model.feature_importances_
    elif hasattr(model, "coef_"):
        coef = model.coef_
        # coef_ can be 2-D for multi-class logistic regression
        if coef.ndim > 1:
            importance = np.abs(coef).mean(axis=0)
        else:
            importance = np.abs(coef)

    if importance is None:
        return pd.DataFrame()

    df_imp = pd.DataFrame({
        "Feature":    feature_cols,
        "Importance": importance,
    }).sort_values("Importance", ascending=False).reset_index(drop=True)

    # Normalise to 0–1 so values are easy to interpret
    total = df_imp["Importance"].sum()
    if total > 0:
        df_imp["Importance"] = (df_imp["Importance"] / total).round(4)

    return df_imp


# ── Plain-language explanations ───────────────────────────────────────────────

def explain_results(task: str, result: dict, feature_importance: pd.DataFrame) -> str:
    """
    Generate a short plain-language explanation of the model results.

    Why plain language?
      The audience is non-programmers. Raw numbers like 'accuracy=0.87'
      or 'R²=0.72' are not self-explanatory without context.

    Returns a markdown string ready to display with st.markdown().
    """
    name    = result["model_name"]
    metrics = result["metrics"]
    lines   = []

    if task == "classification":
        acc = metrics["accuracy"]
        pct = round(acc * 100, 1)
        lines.append(f"**{name}** correctly predicted **{pct}%** of the test cases.")
        if acc >= 0.9:
            lines.append("🟢 That is **excellent** performance.")
        elif acc >= 0.75:
            lines.append("🟡 That is **good** performance for a simple model.")
        elif acc >= 0.6:
            lines.append("🟠 That is **fair** — there is room to improve (more data or feature engineering).")
        else:
            lines.append("🔴 That is **weak** — the model struggles. Try different features or more data.")

    else:
        r2  = metrics["r2"]
        mae = metrics["mae"]
        lines.append(f"**{name}** explains **{round(r2 * 100, 1)}%** of the variation in the target (R² = {r2}).")
        lines.append(f"On average, its predictions are off by **{mae:.2f}** units (MAE).")
        if r2 >= 0.85:
            lines.append("🟢 **Excellent** fit.")
        elif r2 >= 0.6:
            lines.append("🟡 **Good** fit — useful for a first model.")
        elif r2 >= 0.3:
            lines.append("🟠 **Fair** — the model captures some patterns but misses others.")
        else:
            lines.append("🔴 **Weak** — consider adding more relevant features.")

    if not feature_importance.empty:
        top = feature_importance.iloc[0]
        lines.append(
            f"\n📌 The most influential feature is **{top['Feature']}** "
            f"(importance score: {top['Importance']:.2%})."
        )

    return "\n\n".join(lines)
