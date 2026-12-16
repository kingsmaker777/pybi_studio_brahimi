"""
pages/3_Charts.py — Build interactive charts with filters and KPI cards.

UI only: calls src/charts.py, src/filters.py, and src/utils.py.
All chart-building and filter logic lives in src/.
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src import charts, filters, utils

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Charts — PyBI Studio", page_icon="📈", layout="wide"
)
st.title("📈 Charts")

if not utils.require_data():
    st.stop()

df = utils.get_dataframe()
col_types = utils.get_col_types()

numeric_cols = col_types.get("numeric", [])
categorical_cols = col_types.get("categorical", [])
datetime_cols = col_types.get("datetime", [])
all_cols = col_types.get("all", list(df.columns))

# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR — Filters
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.header("🔽 Filters")

    category_filter_selections = {}
    range_filter_selections = {}

    # Category filters (up to 3 categorical columns shown)
    if categorical_cols:
        st.subheader("Category filters")
        for col in categorical_cols[:3]:
            unique_vals = sorted(df[col].dropna().unique().tolist())
            selected = st.multiselect(
                col,
                options=unique_vals,
                default=[],
                key=f"cf_{col}",
                help=f"Leave empty to show all values of {col}",
            )
            category_filter_selections[col] = selected

    # Numeric range filters (up to 3 numeric columns shown)
    if numeric_cols:
        st.subheader("Range filters")
        for col in numeric_cols[:3]:
            col_min = float(df[col].min())
            col_max = float(df[col].max())
            if col_min < col_max:
                low, high = st.slider(
                    col,
                    min_value=col_min,
                    max_value=col_max,
                    value=(col_min, col_max),
                    key=f"rf_{col}",
                )
                if low != col_min or high != col_max:
                    range_filter_selections[col] = (low, high)

# Apply filters
filtered_df = filters.apply_all_filters(
    df, category_filter_selections, range_filter_selections
)

# Show how many rows remain after filtering
st.caption(
    f"Showing **{len(filtered_df):,}** of **{len(df):,}** rows "
    + ("(filters active)" if (category_filter_selections or range_filter_selections) else "")
)

if filtered_df.empty:
    st.warning("⚠️ No rows match the current filters. Adjust the filters in the sidebar.")
    st.stop()

# ═══════════════════════════════════════════════════════════════════════════════
# KPI CARDS
# ═══════════════════════════════════════════════════════════════════════════════
st.subheader("📌 KPI Cards")

if not numeric_cols:
    st.info("No numeric columns available for KPI cards.")
else:
    kpi_cols = st.columns(min(5, len(numeric_cols)))
    for i, col in enumerate(numeric_cols[:5]):
        agg = st.selectbox(
            f"{col}",
            options=filters.AGGREGATIONS,
            key=f"kpi_agg_{col}",
        )
        value = filters.compute_kpi(filtered_df, col, agg)
        label = f"{agg.capitalize()} of {col}"
        # Format nicely: integers stay int, floats get 2dp
        if isinstance(value, float) and not value.is_integer():
            display = f"{value:,.2f}"
        else:
            display = f"{int(value):,}"
        kpi_cols[i % len(kpi_cols)].metric(label, display)

st.divider()

# ═══════════════════════════════════════════════════════════════════════════════
# CHART BUILDER
# ═══════════════════════════════════════════════════════════════════════════════
st.subheader("📊 Build a Chart")

# --- Chart type selector ---
chart_type = st.selectbox("Chart type", charts.CHART_TYPES, key="chart_type")

# --- Column selectors change based on chart type ---
options = {}

if chart_type == "Bar":
    c1, c2, c3 = st.columns(3)
    options["x"] = c1.selectbox("X axis (category)", all_cols, key="bar_x")
    options["y"] = c2.selectbox("Y axis (numeric)", numeric_cols or all_cols, key="bar_y")
    options["color"] = c3.selectbox("Color by (optional)", ["None"] + categorical_cols, key="bar_c")
    if options["color"] == "None":
        options["color"] = None

elif chart_type == "Line":
    c1, c2, c3 = st.columns(3)
    options["x"] = c1.selectbox("X axis", all_cols, key="line_x")
    options["y"] = c2.selectbox("Y axis (numeric)", numeric_cols or all_cols, key="line_y")
    options["color"] = c3.selectbox("Color by (optional)", ["None"] + categorical_cols, key="line_c")
    if options["color"] == "None":
        options["color"] = None

elif chart_type == "Scatter":
    c1, c2, c3, c4 = st.columns(4)
    options["x"] = c1.selectbox("X axis (numeric)", numeric_cols or all_cols, key="sc_x")
    options["y"] = c2.selectbox("Y axis (numeric)", numeric_cols or all_cols, key="sc_y")
    options["color"] = c3.selectbox("Color by (optional)", ["None"] + categorical_cols, key="sc_c")
    options["size"] = c4.selectbox("Size by (optional)", ["None"] + numeric_cols, key="sc_s")
    if options["color"] == "None":
        options["color"] = None
    if options["size"] == "None":
        options["size"] = None

elif chart_type == "Histogram":
    c1, c2, c3 = st.columns(3)
    options["col"] = c1.selectbox("Column", numeric_cols or all_cols, key="hist_col")
    options["bins"] = c2.slider("Number of bins", 5, 100, 20, key="hist_bins")
    options["color"] = c3.selectbox("Color by (optional)", ["None"] + categorical_cols, key="hist_c")
    if options["color"] == "None":
        options["color"] = None

elif chart_type == "Box":
    c1, c2 = st.columns(2)
    options["y"] = c1.selectbox("Value column (numeric)", numeric_cols or all_cols, key="box_y")
    options["x"] = c2.selectbox("Group by (optional)", ["None"] + categorical_cols, key="box_x")
    if options["x"] == "None":
        options["x"] = None

elif chart_type == "Pie":
    c1, c2 = st.columns(2)
    options["names"] = c1.selectbox("Category column", categorical_cols or all_cols, key="pie_n")
    options["values"] = c2.selectbox("Value column (numeric)", numeric_cols or all_cols, key="pie_v")

elif chart_type == "Heatmap":
    selected_num = st.multiselect(
        "Numeric columns to include",
        numeric_cols,
        default=numeric_cols[:6] if len(numeric_cols) >= 2 else numeric_cols,
        key="hm_cols",
    )
    options["numeric_cols"] = selected_num

# ═══════════════════════════════════════════════════════════════════════════════
# SUGGEST CHARTS BUTTON
# ═══════════════════════════════════════════════════════════════════════════════
st.divider()
st.subheader("💡 Suggest Charts")

sg_c1, sg_c2 = st.columns(2)
sg_col1 = sg_c1.selectbox("First column", all_cols, key="sg_col1")
sg_col2 = sg_c2.selectbox("Second column (optional)", ["None"] + all_cols, key="sg_col2")

def _get_type(col_name: str) -> str:
    """Return the type label for a column name."""
    if col_name in numeric_cols:
        return "numeric"
    if col_name in datetime_cols:
        return "datetime"
    return "categorical"

if st.button("🔍 Suggest chart types", key="suggest_btn"):
    col2_actual = None if sg_col2 == "None" else sg_col2
    type2 = _get_type(col2_actual) if col2_actual else None
    suggestions = charts.suggest_charts(
        sg_col1, col2_actual, _get_type(sg_col1), type2
    )
    if suggestions:
        st.markdown("**Recommended chart types:**")
        for s in suggestions:
            st.markdown(f"- **{s['chart']}** — {s['reason']}")
    else:
        st.info("No suggestions for this column combination.")

# ═══════════════════════════════════════════════════════════════════════════════
# RENDER CHART
# ═══════════════════════════════════════════════════════════════════════════════
st.divider()
if st.button("▶ Build chart", type="primary", key="build_btn"):
    try:
        fig = charts.build_chart(chart_type, filtered_df, options)
        st.plotly_chart(fig, use_container_width=True)

        # Offer to save this chart to the dashboard
        st.session_state.setdefault("dashboard_charts", [])
        if st.button("➕ Add to Dashboard", key="add_dash"):
            st.session_state["dashboard_charts"].append({
                "chart_type": chart_type,
                "options": options,
                "title": fig.layout.title.text or chart_type,
            })
            st.success("Chart added to Dashboard!")

    except ValueError as e:
        st.error(f"❌ Could not build chart: {e}")
    except Exception as e:
        st.error(f"❌ Unexpected error: {e}")
