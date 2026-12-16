"""
src/charts.py — Build Plotly charts and suggest chart types.

Why Plotly?
  Interactive (zoom, hover, pan) out of the box, renders natively
  in Streamlit, and can export to standalone HTML for the Dashboard page.

Rule: every builder takes only column names and a DataFrame as inputs —
no hardcoded names anywhere.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# ── Chart type registry ───────────────────────────────────────────────────────

CHART_TYPES = ["Bar", "Line", "Scatter", "Histogram", "Box", "Pie", "Heatmap"]


# ── Individual chart builders ─────────────────────────────────────────────────

def build_bar(df: pd.DataFrame, x_col: str, y_col: str, color_col: str | None = None) -> go.Figure:
    """
    Bar chart: categorical x-axis, numeric y-axis, optional color grouping.

    Why bar: best for comparing totals or counts across discrete categories.
    """
    fig = px.bar(
        df,
        x=x_col,
        y=y_col,
        color=color_col,
        title=f"{y_col} by {x_col}",
        barmode="group",
    )
    fig.update_layout(xaxis_title=x_col, yaxis_title=y_col)
    return fig


def build_line(df: pd.DataFrame, x_col: str, y_col: str, color_col: str | None = None) -> go.Figure:
    """
    Line chart: best for trends over time or ordered categories.
    """
    fig = px.line(
        df,
        x=x_col,
        y=y_col,
        color=color_col,
        title=f"{y_col} over {x_col}",
        markers=True,
    )
    fig.update_layout(xaxis_title=x_col, yaxis_title=y_col)
    return fig


def build_scatter(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    color_col: str | None = None,
    size_col: str | None = None,
) -> go.Figure:
    """
    Scatter plot: reveals relationships between two numeric columns.
    Optional color and size encode extra dimensions without extra charts.
    """
    fig = px.scatter(
        df,
        x=x_col,
        y=y_col,
        color=color_col,
        size=size_col,
        title=f"{y_col} vs {x_col}",
        hover_data=df.columns.tolist(),
    )
    fig.update_layout(xaxis_title=x_col, yaxis_title=y_col)
    return fig


def build_histogram(df: pd.DataFrame, col: str, bins: int = 20, color_col: str | None = None) -> go.Figure:
    """
    Histogram: shows the distribution of a single numeric column.
    """
    fig = px.histogram(
        df,
        x=col,
        nbins=bins,
        color=color_col,
        title=f"Distribution of {col}",
    )
    fig.update_layout(xaxis_title=col, yaxis_title="Count")
    return fig


def build_box(df: pd.DataFrame, y_col: str, x_col: str | None = None) -> go.Figure:
    """
    Box plot: shows median, quartiles, and outliers.
    Optional x groups the boxes by category — good for comparing distributions.
    """
    fig = px.box(
        df,
        x=x_col,
        y=y_col,
        title=f"Distribution of {y_col}" + (f" by {x_col}" if x_col else ""),
        points="outliers",   # show outlier dots only
    )
    fig.update_layout(yaxis_title=y_col)
    return fig


def build_pie(df: pd.DataFrame, names_col: str, values_col: str) -> go.Figure:
    """
    Pie chart: best for showing the share of a whole.
    Aggregates values_col by names_col before plotting.
    """
    agg = df.groupby(names_col)[values_col].sum().reset_index()
    fig = px.pie(
        agg,
        names=names_col,
        values=values_col,
        title=f"{values_col} share by {names_col}",
    )
    return fig


def build_heatmap(df: pd.DataFrame, numeric_cols: list[str]) -> go.Figure:
    """
    Correlation heatmap: shows Pearson correlation between all numeric columns.

    Why correlation heatmap?
      Quickly reveals which variables move together — useful before ML.
    """
    if len(numeric_cols) < 2:
        raise ValueError("Heatmap needs at least 2 numeric columns.")

    corr = df[numeric_cols].corr()
    fig = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Correlation Heatmap",
        aspect="auto",
    )
    return fig


# ── Dispatcher — builds any chart by name ─────────────────────────────────────

def build_chart(chart_type: str, df: pd.DataFrame, options: dict) -> go.Figure:
    """
    Build a chart by type name.  Called by both the Charts page and the
    Dashboard page so both use the same code path.

    Parameters
    ----------
    chart_type : one of CHART_TYPES
    df         : (filtered) DataFrame
    options    : dict of kwargs specific to each chart type (see pages/3_Charts.py)

    Returns a Plotly Figure.
    """
    t = chart_type.lower()

    if t == "bar":
        return build_bar(df, options["x"], options["y"], options.get("color"))
    elif t == "line":
        return build_line(df, options["x"], options["y"], options.get("color"))
    elif t == "scatter":
        return build_scatter(
            df, options["x"], options["y"],
            options.get("color"), options.get("size")
        )
    elif t == "histogram":
        return build_histogram(df, options["col"], options.get("bins", 20), options.get("color"))
    elif t == "box":
        return build_box(df, options["y"], options.get("x"))
    elif t == "pie":
        return build_pie(df, options["names"], options["values"])
    elif t == "heatmap":
        return build_heatmap(df, options["numeric_cols"])
    else:
        raise ValueError(f"Unknown chart type: '{chart_type}'.")


# ── Chart suggestion engine ───────────────────────────────────────────────────

def suggest_charts(
    col1: str,
    col2: str | None,
    col1_type: str,
    col2_type: str | None,
) -> list[dict]:
    """
    Suggest chart types based on the detected types of the selected columns.

    Rules (simple and explainable):
      numeric  × numeric   → Scatter (primary), Line, Histogram
      category × numeric   → Bar (primary), Box, Pie
      datetime × numeric   → Line (primary), Bar
      category × category  → Bar (count), Pie
      single numeric only  → Histogram, Box
      single category only → Bar (count), Pie

    Parameters
    ----------
    col1      : name of first selected column
    col2      : name of second selected column (or None)
    col1_type : "numeric", "categorical", or "datetime"
    col2_type : same, or None

    Returns a list of dicts: [{"chart": "Bar", "reason": "..."}, ...]
    """
    suggestions = []

    def add(chart, reason):
        suggestions.append({"chart": chart, "reason": reason})

    # --- Two columns selected ---
    if col2 is not None:
        pair = tuple(sorted([col1_type, col2_type]))

        if pair == ("numeric", "numeric"):
            add("Scatter", f"Two numeric columns → reveals the relationship between {col1} and {col2}.")
            add("Line", f"If {col1} is ordered, a line shows the trend.")
            add("Histogram", f"Show the distribution of either column individually.")

        elif "categorical" in pair and "numeric" in pair:
            cat = col1 if col1_type == "categorical" else col2
            num = col1 if col1_type == "numeric" else col2
            add("Bar", f"Compare {num} totals across {cat} categories.")
            add("Box", f"Show the spread and median of {num} for each {cat} group.")
            add("Pie", f"Show {num} as a share of the total for each {cat}.")

        elif "datetime" in pair and "numeric" in pair:
            num = col1 if col1_type == "numeric" else col2
            add("Line", f"Plot {num} over time — the natural choice for time-series data.")
            add("Bar", f"Bar chart of {num} per time period.")

        elif pair == ("categorical", "categorical"):
            add("Bar", "Count how often each combination of categories appears.")
            add("Pie", "Show the share of each category.")

    # --- Single column only ---
    else:
        if col1_type == "numeric":
            add("Histogram", f"Show how the values of {col1} are distributed.")
            add("Box", f"Show the median and spread of {col1} including outliers.")
        elif col1_type == "categorical":
            add("Bar", f"Count how many times each {col1} value appears.")
            add("Pie", f"Show the share of each {col1} category.")
        elif col1_type == "datetime":
            add("Histogram", f"Show how {col1} events are distributed over time.")

    return suggestions
