"""
src/dashboard.py — Dashboard layout management, HTML export, JSON save/load.

Why this module exists:
  The user wants to combine several charts and KPI cards on one page,
  share the result without needing Python installed, and re-open the
  same layout later without rebuilding it from scratch.

Design decisions:
  - HTML export uses Plotly's built-in to_html() with include_plotlyjs="cdn"
    so the file is self-contained but small (loads Plotly from a CDN).
  - Layout is stored as plain JSON (chart type + options dict) so it is
    human-readable and can be edited in a text editor.
"""

import json
import os
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.charts import build_chart
from src.filters import compute_kpi


# ── Layout helpers ────────────────────────────────────────────────────────────

def empty_dashboard() -> dict:
    """
    Return a blank dashboard layout dict.

    Structure:
      {
        "title":  str,
        "charts": [ {chart_type, options, title}, ... ],
        "kpis":   [ {column, aggregation}, ... ],
      }
    """
    return {"title": "My Dashboard", "charts": [], "kpis": []}


def add_chart_to_layout(layout: dict, chart_type: str, options: dict, title: str) -> dict:
    """
    Append a chart specification to the dashboard layout.

    Parameters
    ----------
    layout     : existing dashboard layout dict (from empty_dashboard or load)
    chart_type : e.g. "Bar", "Scatter"
    options    : dict of column name args for that chart type
    title      : display title for the chart panel

    Returns the updated layout dict.
    """
    layout = dict(layout)  # shallow copy so we don't mutate the caller's dict
    layout["charts"] = layout.get("charts", []) + [
        {"chart_type": chart_type, "options": options, "title": title}
    ]
    return layout


def remove_chart_from_layout(layout: dict, index: int) -> dict:
    """Remove the chart at position `index` from the layout."""
    layout = dict(layout)
    charts = list(layout.get("charts", []))
    if 0 <= index < len(charts):
        charts.pop(index)
    layout["charts"] = charts
    return layout


def add_kpi_to_layout(layout: dict, column: str, aggregation: str) -> dict:
    """Append a KPI card specification to the layout."""
    layout = dict(layout)
    layout["kpis"] = layout.get("kpis", []) + [
        {"column": column, "aggregation": aggregation}
    ]
    return layout


def remove_kpi_from_layout(layout: dict, index: int) -> dict:
    """Remove the KPI card at position `index` from the layout."""
    layout = dict(layout)
    kpis = list(layout.get("kpis", []))
    if 0 <= index < len(kpis):
        kpis.pop(index)
    layout["kpis"] = kpis
    return layout


# ── JSON save / load ──────────────────────────────────────────────────────────

def save_layout(layout: dict, path: str) -> None:
    """
    Save the dashboard layout to a JSON file.

    Parameters
    ----------
    layout : dashboard layout dict
    path   : file path to write (will overwrite if it exists)
    """
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(layout, f, indent=2)


def load_layout(path: str) -> dict:
    """
    Load a dashboard layout from a JSON file.

    Returns the layout dict.

    Raises
    ------
    FileNotFoundError if the file does not exist.
    ValueError        if the file is not valid JSON.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Layout file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Could not parse layout file: {e}")


def load_layout_from_upload(uploaded_file) -> dict:
    """
    Load a dashboard layout from a Streamlit UploadedFile object.

    Raises ValueError if the file is not valid JSON.
    """
    try:
        content = uploaded_file.read().decode("utf-8")
        return json.loads(content)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise ValueError(f"Could not parse uploaded layout file: {e}")


# ── HTML export ───────────────────────────────────────────────────────────────

def export_to_html(layout: dict, df: pd.DataFrame, output_path: str) -> str:
    """
    Render all charts in the layout and write a standalone HTML file.

    Why standalone HTML?
      The user can share it by email or attach it to a report — no Python
      or server needed to view it. Plotly is loaded from a CDN link.

    Parameters
    ----------
    layout      : dashboard layout dict
    df          : the current (possibly filtered) DataFrame
    output_path : where to write the .html file

    Returns the output_path string on success.
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    chart_specs = layout.get("charts", [])
    kpi_specs   = layout.get("kpis", [])
    title       = layout.get("title", "Dashboard")

    # --- Build HTML sections ---
    html_parts = [_html_header(title)]

    # KPI cards row
    if kpi_specs:
        html_parts.append(_html_kpi_row(df, kpi_specs))

    # Chart panels
    for spec in chart_specs:
        try:
            fig = build_chart(spec["chart_type"], df, spec["options"])
            fig.update_layout(title_text=spec.get("title", spec["chart_type"]))
            # include_plotlyjs only on the first chart; others reference the same script
            include_js = "cdn" if spec == chart_specs[0] else False
            chart_html = fig.to_html(
                full_html=False,
                include_plotlyjs=include_js,
                config={"responsive": True},
            )
            html_parts.append(f'<div class="chart-panel">{chart_html}</div>')
        except Exception as e:
            html_parts.append(f'<p class="error">Could not render chart: {e}</p>')

    html_parts.append(_html_footer())

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(html_parts))

    return output_path


# ── Private HTML helpers ──────────────────────────────────────────────────────

def _html_header(title: str) -> str:
    """Return the HTML <head> and opening <body> with basic CSS."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <style>
    body  {{ font-family: Arial, sans-serif; margin: 0; padding: 20px;
             background: #f8f9fa; color: #212529; }}
    h1    {{ font-size: 1.8rem; margin-bottom: 1rem; }}
    .kpi-row  {{ display: flex; flex-wrap: wrap; gap: 16px; margin-bottom: 24px; }}
    .kpi-card {{ background: white; border-radius: 8px; padding: 16px 24px;
                 box-shadow: 0 1px 4px rgba(0,0,0,.12); min-width: 140px; }}
    .kpi-label {{ font-size: .8rem; color: #6c757d; margin-bottom: 4px; }}
    .kpi-value {{ font-size: 1.6rem; font-weight: 700; }}
    .chart-panel {{ background: white; border-radius: 8px; padding: 12px;
                    box-shadow: 0 1px 4px rgba(0,0,0,.12); margin-bottom: 24px; }}
    .error {{ color: #dc3545; padding: 8px; }}
  </style>
</head>
<body>
<h1>📊 {title}</h1>
"""


def _html_kpi_row(df: pd.DataFrame, kpi_specs: list) -> str:
    """Return HTML for a row of KPI cards."""
    cards = ['<div class="kpi-row">']
    for spec in kpi_specs:
        col = spec["column"]
        agg = spec["aggregation"]
        try:
            value = compute_kpi(df, col, agg)
            if isinstance(value, float) and not value.is_integer():
                display = f"{value:,.2f}"
            else:
                display = f"{int(value):,}"
        except Exception:
            display = "N/A"
        label = f"{agg.capitalize()} of {col}"
        cards.append(
            f'<div class="kpi-card">'
            f'<div class="kpi-label">{label}</div>'
            f'<div class="kpi-value">{display}</div>'
            f'</div>'
        )
    cards.append("</div>")
    return "\n".join(cards)


def _html_footer() -> str:
    """Return the closing HTML tags."""
    return "</body>\n</html>"
