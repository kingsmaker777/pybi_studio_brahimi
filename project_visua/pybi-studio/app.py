"""
app.py — PyBI Studio entry point.

Streamlit multi-page apps use the `pages/` folder automatically.
This file sets the home page and global configuration.
"""

import streamlit as st

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PyBI Studio",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Home screen ───────────────────────────────────────────────────────────────
st.title("📊 PyBI Studio")
st.subheader("Your personal Business Intelligence tool")

st.markdown(
    """
    Welcome! Use the **sidebar** to navigate between pages.

    | Page | What you can do |
    |------|----------------|
    | 📂 Load Data | Upload a CSV or Excel file and preview it |
    | 🔍 Data Quality | Find and fix missing values, duplicates, outliers |
    | 📈 Charts | Build interactive charts with filters and KPI cards |
    | 🗂️ Dashboard | Combine charts, export to HTML |
    | 🤖 Machine Learning | Train and evaluate simple ML models |

    **Start by uploading a dataset on the Load Data page →**
    """
)

st.info(
    "No dataset yet? Sample files are in `data/samples/`. "
    "Upload any of them on the Load Data page to explore the app."
)
