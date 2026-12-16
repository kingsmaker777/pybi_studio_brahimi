"""
pages/5_Machine_Learning.py — Train and evaluate simple ML models.

UI only: calls src/ml.py for all logic.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src import ml, utils

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Machine Learning — PyBI Studio", page_icon="🤖", layout="wide"
)
st.title("🤖 Machine Learning")

if not utils.require_data():
    st.stop()

df = utils.get_dataframe()
col_types = utils.get_col_types()
all_cols      = col_types.get("all", list(df.columns))
numeric_cols  = col_types.get("numeric", [])

st.markdown(
    "Pick a **target** column (what you want to predict) and **feature** columns "
    "(what the model learns from). PyBI Studio will auto-detect classification vs regression."
)

# ═══════════════════════════════════════════════════════════════════════════════
# COLUMN SELECTION
# ═══════════════════════════════════════════════════════════════════════════════
c1, c2 = st.columns([1, 2])

with c1:
    target_col = st.selectbox(
        "🎯 Target column (what to predict)",
        all_cols,
        help="The column you want the model to predict.",
    )

    # Auto-detect task and show it
    task = ml.detect_task(df, target_col)
    if task == "classification":
        st.info("🏷️ **Task detected: Classification**  \nPredicting a category or class.")
    else:
        st.info("📏 **Task detected: Regression**  \nPredicting a numeric value.")

with c2:
    # Exclude the target from features
    feature_options = [c for c in all_cols if c != target_col]
    # Pre-select numeric columns as a sensible default
    default_features = [c for c in numeric_cols if c != target_col][:5]
    feature_cols = st.multiselect(
        "📐 Feature columns (inputs the model learns from)",
        feature_options,
        default=default_features,
        help="Choose the columns that could help predict the target.",
    )

st.caption(
    f"Dataset: **{len(df):,} rows**  |  "
    f"Training split: **{round((1 - ml.TEST_SIZE) * 100)}%**  |  "
    f"Test split: **{round(ml.TEST_SIZE * 100)}%**  |  "
    f"Random seed: {ml.RANDOM_STATE}"
)

# ═══════════════════════════════════════════════════════════════════════════════
# TRAIN
# ═══════════════════════════════════════════════════════════════════════════════
st.divider()

if st.button("🚀 Train models", type="primary", key="ml_train"):
    if not feature_cols:
        st.error("❌ Please select at least one feature column.")
        st.stop()

    with st.spinner("Training models…"):
        try:
            X_train, X_test, y_train, y_test, label_enc = ml.prepare_data(
                df, target_col, feature_cols
            )
            results = ml.train_all_models(task, X_train, X_test, y_train, y_test)
        except ValueError as e:
            st.error(f"❌ {e}")
            st.stop()

    st.success(f"✅ Trained {len(results)} models on {len(X_train)} training rows, tested on {len(X_test)} rows.")

    # ── Model comparison table ────────────────────────────────────────────────
    st.subheader("📊 Model Comparison")

    if task == "classification":
        compare_rows = [
            {
                "Model": r["model_name"],
                "Accuracy": f"{r['metrics']['accuracy']:.2%}",
                "Accuracy (raw)": r["metrics"]["accuracy"],
            }
            for r in results
        ]
        compare_df = pd.DataFrame(compare_rows)
        st.dataframe(
            compare_df[["Model", "Accuracy"]],
            use_container_width=True,
            hide_index=True,
        )
        best_label = "accuracy"
    else:
        compare_rows = [
            {
                "Model": r["model_name"],
                "R²": r["metrics"]["r2"],
                "MAE": r["metrics"]["mae"],
            }
            for r in results
        ]
        compare_df = pd.DataFrame(compare_rows)
        st.dataframe(compare_df, use_container_width=True, hide_index=True)
        best_label = "R²"

    best = results[0]
    st.markdown(f"🏆 **Best model: {best['model_name']}**")

    # ── Per-model detail tabs ─────────────────────────────────────────────────
    st.subheader("🔍 Detailed Results")
    tabs = st.tabs([r["model_name"] for r in results])

    for tab, result in zip(tabs, results):
        with tab:
            feat_imp = ml.get_feature_importance(result["model"], feature_cols)
            explanation = ml.explain_results(task, result, feat_imp)

            # Plain-language explanation
            st.markdown("### 💬 Plain-language explanation")
            st.markdown(explanation)

            col_a, col_b = st.columns(2)

            # --- Metrics ---
            with col_a:
                st.markdown("### 📈 Metrics")
                if task == "classification":
                    st.metric("Accuracy", f"{result['metrics']['accuracy']:.2%}")

                    # Confusion matrix heatmap
                    cm = result["metrics"]["confusion_matrix"]
                    raw_labels = result["metrics"].get("labels", list(range(len(cm))))
                    classes = (
                        [str(label_enc.inverse_transform([lbl])[0]) for lbl in raw_labels]
                        if label_enc is not None
                        else [str(lbl) for lbl in raw_labels]
                    )
                    cm_df = pd.DataFrame(cm, index=classes, columns=classes)
                    fig_cm = px.imshow(
                        cm_df,
                        text_auto=True,
                        color_continuous_scale="Blues",
                        title="Confusion Matrix",
                        labels={"x": "Predicted", "y": "Actual"},
                        aspect="auto",
                    )
                    st.plotly_chart(fig_cm, use_container_width=True)

                else:
                    st.metric("R²", result["metrics"]["r2"])
                    st.metric("MAE", result["metrics"]["mae"])

                    # Actual vs Predicted scatter
                    preds_df = pd.DataFrame({
                        "Actual":    result["y_test"],
                        "Predicted": result["y_pred"],
                    })
                    fig_pred = px.scatter(
                        preds_df,
                        x="Actual",
                        y="Predicted",
                        title="Actual vs Predicted (green dashed = ideal fit)",
                    )
                    # Perfect-prediction reference line
                    mn = float(preds_df[["Actual", "Predicted"]].min().min())
                    mx = float(preds_df[["Actual", "Predicted"]].max().max())
                    fig_pred.add_shape(
                        type="line",
                        x0=mn, y0=mn, x1=mx, y1=mx,
                        line=dict(color="green", dash="dash"),
                    )
                    st.plotly_chart(fig_pred, use_container_width=True)

            # --- Feature importance ---
            with col_b:
                st.markdown("### 🏅 Feature Importance")
                if feat_imp.empty:
                    st.info("Feature importance not available for this model type.")
                else:
                    fig_imp = px.bar(
                        feat_imp,
                        x="Importance",
                        y="Feature",
                        orientation="h",
                        title="Feature Importance (normalised)",
                        color="Importance",
                        color_continuous_scale="Blues",
                    )
                    fig_imp.update_layout(yaxis={"categoryorder": "total ascending"})
                    st.plotly_chart(fig_imp, use_container_width=True)

                    st.dataframe(
                        feat_imp.style.format({"Importance": "{:.2%}"}),
                        use_container_width=True,
                        hide_index=True,
                    )
