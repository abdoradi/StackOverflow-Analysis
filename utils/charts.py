"""
Shared chart helpers with a cohesive, modern slate-and-blue palette.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


# Curated accessible palette
COLORS = [
    "#2563EB",  # Royal Blue
    "#0D9488",  # Teal
    "#6366F1",  # Indigo
    "#F59E0B",  # Amber
    "#E11D48",  # Rose
    "#8B5CF6",  # Violet
    "#0284C7",  # Sky
    "#10B981",  # Emerald
    "#64748B",  # Slate
]

PRIMARY   = "#2563EB"
SECONDARY = "#0D9488"
ACCENT    = "#F59E0B"
DANGER    = "#E11D48"
MUTED     = "#64748B"


def style_fig(fig: go.Figure, title: str = "", height: int = 380) -> go.Figure:
    """Apply consistent typography, gridlines, and light-card styling to any Plotly figure."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=14, color="#0F172A", family="Inter, Segoe UI, sans-serif"),
            x=0.01,
            xanchor="left",
        ),
        height=height,
        margin=dict(l=12, r=16, t=48, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#334155"),
        legend=dict(
            bgcolor="rgba(255,255,255,0.85)",
            bordercolor="#E2E8F0",
            borderwidth=1,
            font=dict(size=11, color="#334155"),
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_size=12,
            font_color="#FFFFFF",
            bordercolor="#0F172A",
        ),
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor="#F1F5F9",
        zeroline=False,
        linecolor="#E2E8F0",
        tickfont=dict(color="#475569"),
        title_font=dict(color="#334155", size=12),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#F1F5F9",
        zeroline=False,
        linecolor="#E2E8F0",
        tickfont=dict(color="#475569"),
        title_font=dict(color="#334155", size=12),
    )
    return fig


def _base_layout(fig, title: str = "", height: int = 380) -> go.Figure:
    """Backward-compatible alias for style_fig."""
    return style_fig(fig, title=title, height=height)


def hbar(
    counts: pd.Series,
    title: str = "",
    top_n: int = 15,
    color: str = PRIMARY,
    x_label: str = "Responses",
) -> go.Figure:
    """Horizontal bar chart sorted so the largest value is at the top."""
    data = counts.head(top_n).sort_values(ascending=True)
    fig = px.bar(
        x=data.values,
        y=data.index,
        orientation="h",
        color_discrete_sequence=[color],
        labels={"x": x_label, "y": ""},
    )
    style_fig(fig, title, height=max(340, len(data) * 26 + 70))
    fig.update_traces(
        marker_line_width=0,
        hovertemplate="%{y}: <b>%{x:,}</b><extra></extra>",
    )
    return fig


def donut(counts: pd.Series, title: str = "", top_n: int = 8) -> go.Figure:
    """Donut chart for proportional breakdowns."""
    data = counts.head(top_n)
    fig = px.pie(
        names=data.index,
        values=data.values,
        hole=0.52,
        color_discrete_sequence=COLORS,
    )
    style_fig(fig, title, height=360)
    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        marker=dict(line=dict(color="#FFFFFF", width=2)),
        hovertemplate="%{label}: <b>%{value:,}</b> (%{percent})<extra></extra>",
    )
    fig.update_layout(
        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.02)
    )
    return fig


def grouped_bar(
    df_wide: pd.DataFrame,
    title: str = "",
    x_label: str = "",
    y_label: str = "Count",
) -> go.Figure:
    """Grouped bar chart from a wide-format DataFrame."""
    fig = px.bar(
        df_wide,
        barmode="group",
        color_discrete_sequence=COLORS,
        labels={"value": y_label, "variable": ""},
    )
    style_fig(fig, title)
    fig.update_layout(xaxis_title=x_label)
    return fig


def scatter(
    x: pd.Series,
    y: pd.Series,
    title: str = "",
    x_label: str = "",
    y_label: str = "",
) -> go.Figure:
    """Scatter plot with soft opacity for dense data."""
    fig = px.scatter(
        x=x,
        y=y,
        opacity=0.3,
        color_discrete_sequence=[PRIMARY],
        labels={"x": x_label, "y": y_label},
    )
    style_fig(fig, title)
    return fig


def box_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str = "",
    x_label: str = "",
    y_label: str = "",
) -> go.Figure:
    """Box plot for distributions across categories."""
    fig = px.box(
        df,
        x=x,
        y=y,
        color_discrete_sequence=[PRIMARY],
        labels={x: x_label, y: y_label},
    )
    style_fig(fig, title, height=440)
    fig.update_layout(xaxis_tickangle=-28)
    return fig


def heatmap(
    pivot: pd.DataFrame,
    title: str = "",
    x_label: str = "",
    y_label: str = "",
) -> go.Figure:
    """Heatmap from a pivot table."""
    fig = px.imshow(
        pivot,
        aspect="auto",
        color_continuous_scale="Blues",
        labels=dict(x=x_label, y=y_label, color="Responses"),
    )
    style_fig(fig, title, height=400)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=False)
    return fig


def dumbbell(
    df: pd.DataFrame,
    label_col: str,
    left_col: str,
    right_col: str,
    title: str = "",
    left_name: str = "Current",
    right_name: str = "Desired",
) -> go.Figure:
    """Dumbbell chart comparing current usage vs. future desire."""
    df = df.sort_values(right_col, ascending=True).tail(20)

    fig = go.Figure()
    for _, row in df.iterrows():
        fig.add_shape(
            type="line",
            x0=row[left_col],
            x1=row[right_col],
            y0=row[label_col],
            y1=row[label_col],
            line=dict(color="#CBD5E1", width=2.5),
        )

    fig.add_trace(
        go.Scatter(
            x=df[left_col],
            y=df[label_col],
            mode="markers",
            marker=dict(size=10, color=PRIMARY, line=dict(color="#FFFFFF", width=1.5)),
            name=left_name,
            hovertemplate="%{y}: <b>%{x:,}</b><extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df[right_col],
            y=df[label_col],
            mode="markers",
            marker=dict(size=10, color=SECONDARY, line=dict(color="#FFFFFF", width=1.5)),
            name=right_name,
            hovertemplate="%{y}: <b>%{x:,}</b><extra></extra>",
        )
    )

    style_fig(fig, title, height=max(420, len(df) * 24 + 70))
    fig.update_layout(
        yaxis=dict(autorange=True),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig
