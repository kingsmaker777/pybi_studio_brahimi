"""
pages/2_Data_Quality.py — Find and fix data quality issues.

UI only: calls src/quality.py for all logic, src/utils.py for
session-state access. Every fix updates the shared DataFrame so
all other pages see the cleaned data immediately.
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src import quality, utils

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Data Quality — PyBI Studio", page_icon="🔍", layout="wide"
)
st.title("🔍 Data Quality")

if not utils.require_data():
    st.stop()

df = utils.get_dataframe()
col_types = utils.get_col_types()

# Show current shape
r, c = df.shape
st.caption(f"Current dataset: **{r:,} rows × {c} columns**")

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 1 — Missing Values
# ═══════════════════════════════════════════════════════════════════════════════
st.header("1 · Missing Values")

missing_df = quality.missing_value_report(df)

if missing_df.empty:
    st.success("✅ No missing values found!")
else:
    st.warning(
        f"⚠️ {missing_df['Missing Count'].sum():,} missing values across "
        f"{len(missing_df)} column(s)."
    )
    st.dataframe(missing_df, use_container_width=True, hide_index=True)

    st.subheader("Fix missing values")
    col_to_fix = st.selectbox(
        "Choose a column to fix",
        options=missing_df["Column"].tolist(),
        key="mv_col",
    )

    # Decide which strategies make sense for the column type
    is_numeric = col_to_fix in col_types.get("numeric", [])
    if is_numeric:
        strategies = ["mean", "median", "mode", "zero", "drop rows"]
    else:
        strategies = ["mode", "empty string", "drop rows"]

    strategy = st.selectbox("Fill strategy", strategies, key="mv_strategy")

    if st.button("Apply fix", key="mv_apply"):
        try:
            if strategy == "drop rows":
                new_df = quality.drop_missing_rows(df, [col_to_fix])
            else:
                new_df = quality.fill_missing(df, col_to_fix, strategy)
            utils.set_dataframe(new_df)
            st.success(
                f"✅ Fixed missing values in **{col_to_fix}** using **{strategy}**. "
                f"Dataset now has {len(new_df):,} rows."
            )
            st.rerun()
        except ValueError as e:
            st.error(f"❌ {e}")

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 2 — Duplicate Rows
# ═══════════════════════════════════════════════════════════════════════════════
st.divider()
st.header("2 · Duplicate Rows")

dup_info = quality.duplicate_report(df)

if dup_info["count"] == 0:
    st.success("✅ No duplicate rows found!")
else:
    st.warning(f"⚠️ {dup_info['count']:,} duplicate row(s) detected.")

    with st.expander("Preview duplicates"):
        st.dataframe(dup_info["examples"], use_container_width=True)

    if st.button("Remove all duplicates", key="dup_remove"):
        new_df = quality.drop_duplicates(df)
        removed = len(df) - len(new_df)
        utils.set_dataframe(new_df)
        st.success(f"✅ Removed {removed:,} duplicate row(s). Dataset now has {len(new_df):,} rows.")
        st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 3 — Outliers
# ═══════════════════════════════════════════════════════════════════════════════
st.divider()
st.header("3 · Outliers (IQR method)")

numeric_cols = col_types.get("numeric", [])

if not numeric_cols:
    st.info("No numeric columns detected — outlier analysis not available.")
else:
    outlier_df = quality.outlier_report(df, numeric_cols)

    if outlier_df.empty or outlier_df["Outlier Count"].sum() == 0:
        st.success("✅ No outliers detected in numeric columns.")
    else:
        total_outliers = int(outlier_df["Outlier Count"].sum())
        st.warning(
            f"⚠️ {total_outliers:,} outlier value(s) detected across "
            f"{(outlier_df['Outlier Count'] > 0).sum()} column(s)."
        )

        # Colour the Outlier Count column without requiring matplotlib
        def _highlight_outliers(val):
            """Highlight positive outlier counts in soft orange/red."""
            if val > 0:
                return "background-color: #ffe5cc; color: #993300; font-weight: bold;"
            return ""

        styled = outlier_df.style.map(_highlight_outliers, subset=["Outlier Count"])
        st.dataframe(styled, use_container_width=True, hide_index=True)

        st.subheader("Inspect & remove outliers")
        cols_with_outliers = outlier_df[outlier_df["Outlier Count"] > 0]["Column"].tolist()
        out_col = st.selectbox("Column to inspect", cols_with_outliers, key="out_col")

        with st.expander("Show outlier rows"):
            out_rows = quality.get_outlier_rows(df, out_col)
            st.dataframe(out_rows, use_container_width=True)

        if st.button(f"Remove outlier rows from '{out_col}'", key="out_remove"):
            new_df = quality.drop_outlier_rows(df, out_col)
            removed = len(df) - len(new_df)
            utils.set_dataframe(new_df)
            st.success(
                f"✅ Removed {removed:,} outlier row(s) from **{out_col}**. "
                f"Dataset now has {len(new_df):,} rows."
            )
            st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 4 — Column Type Issues
# ═══════════════════════════════════════════════════════════════════════════════
st.divider()
st.header("4 · Column Type Fix")

st.markdown(
    "If a column was detected with the wrong type (e.g. a date stored as text), "
    "convert it here."
)

type_col = st.selectbox(
    "Column to convert",
    options=df.columns.tolist(),
    key="type_col",
)
current_type = str(df[type_col].dtype)
st.caption(f"Current pandas dtype: `{current_type}`")

target_type = st.radio(
    "Convert to",
    ["numeric", "text", "datetime"],
    horizontal=True,
    key="target_type",
)

if st.button("Convert column type", key="type_apply"):
    try:
        new_df = quality.cast_column(df, type_col, target_type)
        # Re-detect column types because one column changed
        from src import data_loader
        new_col_types = data_loader.detect_column_types(new_df)
        utils.set_dataframe(new_df)
        utils.set_col_types(new_col_types)
        st.success(f"✅ Converted **{type_col}** to **{target_type}**.")
        st.rerun()
    except ValueError as e:
        st.error(f"❌ {e}")

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 5 — Current data snapshot
# ═══════════════════════════════════════════════════════════════════════════════
st.divider()
with st.expander("📋 Current dataset snapshot (after all fixes)"):
    st.dataframe(df.head(50), use_container_width=True)
    st.caption(f"{len(df):,} rows × {len(df.columns)} columns")
