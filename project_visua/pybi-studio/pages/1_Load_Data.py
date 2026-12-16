"""
pages/1_Load_Data.py — Upload a dataset and preview it.

UI only: this file calls src/data_loader.py for all logic and
src/utils.py to store the result in session state.
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import sys

# Make sure src/ is importable when running from the project root
sys.path.insert(0, str(Path(__file__).parent.parent))

from src import data_loader, utils

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="Load Data — PyBI Studio", page_icon="📂", layout="wide")
st.title("📂 Load Data")
st.markdown("Upload a CSV or Excel file to get started.")

# ── File uploader ─────────────────────────────────────────────────────────────
uploaded = st.file_uploader(
    "Choose a file",
    type=["csv", "xlsx", "xls"],
    help="Supported formats: CSV, Excel (.xlsx, .xls)",
)

# ── Load & store ──────────────────────────────────────────────────────────────
if uploaded is not None:
    try:
        df = data_loader.load_file(uploaded)
        col_types = data_loader.detect_column_types(df)

        # Store in session state so all other pages can access the data
        utils.set_dataframe(df)
        utils.set_col_types(col_types)

        st.success(f"✅ Loaded **{uploaded.name}** successfully!")

    except ValueError as e:
        st.error(f"❌ Could not load file: {e}")
        st.stop()

# ── Display (only if data is loaded) ──────────────────────────────────────────
df = utils.get_dataframe()
col_types = utils.get_col_types()

if df is not None and col_types is not None:
    summary = data_loader.get_summary(df, col_types)

    # --- KPI row ---
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Rows", f"{summary['rows']:,}")
    c2.metric("Columns", summary["columns"])
    c3.metric("Numeric cols", summary["numeric_count"])
    c4.metric("Categorical cols", summary["categorical_count"])
    c5.metric("Datetime cols", summary["datetime_count"])

    st.caption(f"Memory usage: {summary['memory_kb']} KB")

    # --- Data preview ---
    st.subheader("Data preview")
    n_rows = st.slider("Rows to preview", min_value=5, max_value=min(200, len(df)), value=20, step=5)
    st.dataframe(df.head(n_rows), use_container_width=True)

    # --- Column type breakdown ---
    st.subheader("Detected column types")

    type_data = []
    for col in df.columns:
        if col in col_types["numeric"]:
            ctype = "🔢 Numeric"
        elif col in col_types["datetime"]:
            ctype = "📅 Datetime"
        else:
            ctype = "🔤 Categorical"
        # Show pandas dtype alongside our category
        type_data.append({"Column": col, "Detected type": ctype, "pandas dtype": str(df[col].dtype)})

    st.dataframe(pd.DataFrame(type_data), use_container_width=True, hide_index=True)

    # --- Quick stats for numeric columns ---
    if col_types["numeric"]:
        with st.expander("📊 Quick statistics (numeric columns)"):
            st.dataframe(df[col_types["numeric"]].describe().T, use_container_width=True)

else:
    st.info("👆 Upload a file above to begin, or try one of the sample files in `data/samples/`.")
