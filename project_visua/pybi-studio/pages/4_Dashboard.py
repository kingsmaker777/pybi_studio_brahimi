"""
pages/4_Dashboard.py — Build a dashboard, then export or save/load its layout.

UI only: calls src/dashboard.py for all logic.
Charts added from the Charts page (session_state["dashboard_charts"])
appear here automatically.
"""

import json
import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from src import dashboard, charts, filters, utils

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard — PyBI Studio", page_icon="🗂️", layout="wide"
)
st.title("🗂️ Dashboard")

if not utils.require_data():
    st.stop()

df = utils.get_dataframe()
col_types = utils.get_col_types()
numeric_cols  = col_types.get("numeric", [])
categorical_cols = col_types.get("categorical", [])
all_cols = col_types.get("all", list(df.columns))

# ── Session state initialisation ──────────────────────────────────────────────
if "layout" not in st.session_state:
    st.session_state["layout"] = dashboard.empty_dashboard()

# Pull in any charts queued from the Charts page
if st.session_state.get("dashboard_charts"):
    for spec in st.session_state.pop("dashboard_charts"):
        st.session_state["layout"] = dashboard.add_chart_to_layout(
            st.session_state["layout"],
            spec["chart_type"],
            spec["options"],
            spec.get("title", spec["chart_type"]),
        )

layout = st.session_state["layout"]

# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR — Add charts, add KPIs, save/load
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    # --- Dashboard title ---
    new_title = st.text_input("Dashboard title", value=layout.get("title", "My Dashboard"))
    if new_title != layout.get("title"):
        layout["title"] = new_title
        st.session_state["layout"] = layout

    st.divider()

    # --- Add a chart ---
    st.subheader("➕ Add a chart")
    chart_type = st.selectbox("Chart type", charts.CHART_TYPES, key="db_chart_type")
    options = {}

    if chart_type == "Bar":
        options["x"] = st.selectbox("X axis", all_cols, key="db_bar_x")
        options["y"] = st.selectbox("Y axis", numeric_cols or all_cols, key="db_bar_y")
        c = st.selectbox("Color by", ["None"] + categorical_cols, key="db_bar_c")
        options["color"] = None if c == "None" else c

    elif chart_type == "Line":
        options["x"] = st.selectbox("X axis", all_cols, key="db_line_x")
        options["y"] = st.selectbox("Y axis", numeric_cols or all_cols, key="db_line_y")
        c = st.selectbox("Color by", ["None"] + categorical_cols, key="db_line_c")
        options["color"] = None if c == "None" else c

    elif chart_type == "Scatter":
        options["x"] = st.selectbox("X axis", numeric_cols or all_cols, key="db_sc_x")
        options["y"] = st.selectbox("Y axis", numeric_cols or all_cols, key="db_sc_y")
        c = st.selectbox("Color by", ["None"] + categorical_cols, key="db_sc_c")
        options["color"] = None if c == "None" else c
        s = st.selectbox("Size by", ["None"] + numeric_cols, key="db_sc_s")
        options["size"] = None if s == "None" else s

    elif chart_type == "Histogram":
        options["col"] = st.selectbox("Column", numeric_cols or all_cols, key="db_hist_col")
        options["bins"] = st.slider("Bins", 5, 100, 20, key="db_hist_bins")
        c = st.selectbox("Color by", ["None"] + categorical_cols, key="db_hist_c")
        options["color"] = None if c == "None" else c

    elif chart_type == "Box":
        options["y"] = st.selectbox("Value column", numeric_cols or all_cols, key="db_box_y")
        x = st.selectbox("Group by", ["None"] + categorical_cols, key="db_box_x")
        options["x"] = None if x == "None" else x

    elif chart_type == "Pie":
        options["names"]  = st.selectbox("Category", categorical_cols or all_cols, key="db_pie_n")
        options["values"] = st.selectbox("Values", numeric_cols or all_cols, key="db_pie_v")

    elif chart_type == "Heatmap":
        sel = st.multiselect("Numeric columns", numeric_cols,
                             default=numeric_cols[:6], key="db_hm_cols")
        options["numeric_cols"] = sel

    chart_title = st.text_input("Chart title", value=f"{chart_type} chart", key="db_chart_title")

    if st.button("Add chart to dashboard", key="db_add_chart"):
        st.session_state["layout"] = dashboard.add_chart_to_layout(
            st.session_state["layout"], chart_type, options, chart_title
        )
        st.rerun()

    st.divider()

    # --- Add a KPI card ---
    st.subheader("📌 Add a KPI card")
    if numeric_cols:
        kpi_col = st.selectbox("Column", numeric_cols, key="db_kpi_col")
        kpi_agg = st.selectbox("Aggregation", filters.AGGREGATIONS, key="db_kpi_agg")
        if st.button("Add KPI card", key="db_add_kpi"):
            st.session_state["layout"] = dashboard.add_kpi_to_layout(
                st.session_state["layout"], kpi_col, kpi_agg
            )
            st.rerun()
    else:
        st.info("No numeric columns for KPI cards.")

    st.divider()

    # --- Save layout as JSON ---
    st.subheader("💾 Save / Load layout")
    if st.button("Save layout as JSON", key="db_save"):
        layout_json = json.dumps(st.session_state["layout"], indent=2)
        st.download_button(
            label="⬇️ Download layout.json",
            data=layout_json,
            file_name="dashboard_layout.json",
            mime="application/json",
            key="db_download_json",
        )

    # --- Load layout from JSON ---
    uploaded_layout = st.file_uploader("Load layout from JSON", type=["json"], key="db_upload_json")
    if uploaded_layout is not None:
        try:
            loaded = dashboard.load_layout_from_upload(uploaded_layout)
            st.session_state["layout"] = loaded
            st.success("Layout loaded!")
            st.rerun()
        except ValueError as e:
            st.error(f"❌ {e}")

    st.divider()

    # --- Clear dashboard ---
    if st.button("🗑️ Clear dashboard", key="db_clear"):
        st.session_state["layout"] = dashboard.empty_dashboard()
        st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN AREA — Render the dashboard
# ═══════════════════════════════════════════════════════════════════════════════
layout = st.session_state["layout"]
chart_specs = layout.get("charts", [])
kpi_specs   = layout.get("kpis", [])

if not chart_specs and not kpi_specs:
    st.info(
        "Your dashboard is empty.  \n"
        "Use the sidebar to add charts or KPI cards, "
        "or go to the **📈 Charts** page and click **➕ Add to Dashboard**."
    )
else:
    # --- KPI row ---
    if kpi_specs:
        st.subheader("📌 KPIs")
        kpi_display_cols = st.columns(min(len(kpi_specs), 5))
        for i, spec in enumerate(kpi_specs):
            col_name = spec["column"]
            agg = spec["aggregation"]
            try:
                value = filters.compute_kpi(df, col_name, agg)
                if isinstance(value, float) and not value.is_integer():
                    display = f"{value:,.2f}"
                else:
                    display = f"{int(value):,}"
            except Exception:
                display = "N/A"
            with kpi_display_cols[i % len(kpi_display_cols)]:
                st.metric(f"{agg.capitalize()} of {col_name}", display)
                if st.button("✕", key=f"rm_kpi_{i}", help="Remove this KPI"):
                    st.session_state["layout"] = dashboard.remove_kpi_from_layout(layout, i)
                    st.rerun()

        st.divider()

    # --- Charts ---
    if chart_specs:
        st.subheader("📊 Charts")
        for i, spec in enumerate(chart_specs):
            col_left, col_right = st.columns([10, 1])
            with col_left:
                try:
                    fig = charts.build_chart(spec["chart_type"], df, spec["options"])
                    fig.update_layout(title_text=spec.get("title", spec["chart_type"]))
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"❌ Could not render '{spec.get('title')}': {e}")
            with col_right:
                st.write("")  # vertical spacer
                if st.button("✕", key=f"rm_chart_{i}", help="Remove this chart"):
                    st.session_state["layout"] = dashboard.remove_chart_from_layout(layout, i)
                    st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# HTML EXPORT
# ═══════════════════════════════════════════════════════════════════════════════
st.divider()
st.subheader("📤 Export to HTML")

if not chart_specs and not kpi_specs:
    st.info("Add at least one chart or KPI card before exporting.")
else:
    if st.button("Generate standalone HTML file", type="primary", key="db_export"):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename  = f"dashboard_{timestamp}.html"
        out_path  = str(Path(__file__).parent.parent / "exports" / filename)

        try:
            dashboard.export_to_html(st.session_state["layout"], df, out_path)
            # Read the file back to offer as a download
            with open(out_path, "r", encoding="utf-8") as f:
                html_bytes = f.read().encode("utf-8")
            st.download_button(
                label=f"⬇️ Download {filename}",
                data=html_bytes,
                file_name=filename,
                mime="text/html",
                key="db_download_html",
            )
            st.success(f"✅ Dashboard exported! Click the button above to download.")
        except Exception as e:
            st.error(f"❌ Export failed: {e}")
