"""
Page 04 — Salary & Career Insights
Question: What influences developer compensation?

2026 columns used:
  Compensation, Currency, Country, YearsCode, WorkExp, Role, Education,
  Employment, WorkSetting, OrgSize, Industry

IMPORTANT analytical notes:
  - 'CompTotal' does not exist in the 2026 dataset — the column is 'Compensation'
  - Never compare values across different currencies
  - Use median, not mean, for skewed distributions
  - Apply IQR-based outlier trimming within each currency
  - Always show sample sizes next to statistics
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from utils.data import to_numeric, has_col, load_yearly_comparison
from utils.charts import style_fig, fix_hbar_labels, PRIMARY, SECONDARY, DANGER

MIN_N_ROLE = 30           # a role needs at least this many respondents (in the selected currency) to be ranked
TOP_BOTTOM_K = 3
TOP_COLOR, BOTTOM_COLOR = "#0F766E", "#BE123C"   # green / red; both pass 4.5:1 against white
from utils.ui import page_header, kpi_row, insight, divider, col_missing


def _clean_salary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Returns a cleaned copy of df with a numeric '_comp' column.
    - Keeps only rows where Compensation is a positive number
    - Keeps only rows where Currency is non-null
    """
    work = df.copy()
    work["_comp"] = to_numeric(work["Compensation"])
    work = work[work["_comp"].gt(0) & work["Currency"].notna()].copy()
    return work


def _apply_iqr_filter(series: pd.Series) -> pd.Series:
    """Remove extreme outliers using the 1.5×IQR rule."""
    q1, q3 = series.quantile([0.05, 0.95])  # use 5th–95th percentile
    return series[(series >= q1) & (series <= q3)]


def show_salary(df: pd.DataFrame):
    page_header(
        "Salary & Career Insights",
        "What influences developer compensation? (Single-currency analysis only)",
    )

    # ── Column check ──────────────────────────────────────────────────────────
    if not has_col(df, "Compensation"):
        st.warning(
            "The `Compensation` column is not available. "
            "This page requires the 2026 survey dataset."
        )
        return
    if not has_col(df, "Currency"):
        st.warning("The `Currency` column is not available. Cannot perform single-currency analysis.")
        return

    work = _clean_salary(df)

    if work.empty:
        st.info("No valid compensation responses found after basic cleaning.")
        return

    # ── Currency selector ─────────────────────────────────────────────────────
    all_currencies = sorted(work["Currency"].astype(str).unique())
    # Default to USD since it has one of the largest respondent pools
    default_idx = next(
        (i for i, c in enumerate(all_currencies) if c.startswith("USD")),
        0,
    )
    selected_currency = st.selectbox(
        "Compare within one currency only",
        all_currencies,
        index=default_idx,
        help="Compensation values cannot be compared across currencies — always select one.",
    )

    work = work[work["Currency"].astype(str) == selected_currency].copy()

    if work.empty:
        st.info(f"No responses in {selected_currency}.")
        return

    # Apply 5th–95th percentile trim
    comp_all = work["_comp"]
    comp_trimmed = _apply_iqr_filter(comp_all)
    work = work[work["_comp"].isin(comp_trimmed)].copy()

    if work.empty:
        st.info("No data remains after outlier trimming.")
        return

    # ── KPIs ──────────────────────────────────────────────────────────────────
    median_comp = work["_comp"].median()
    p25 = work["_comp"].quantile(0.25)
    p75 = work["_comp"].quantile(0.75)

    curr_code = selected_currency[:3]
    sal_yearly = load_yearly_comparison()["salary"]
    med_delta = selected_currency
    if "2025" in sal_yearly:
        s25 = sal_yearly["2025"]
        s25 = s25[s25["_code"] == curr_code]["_comp"]
        if len(s25) >= 20:
            s25 = _apply_iqr_filter(s25)
            med25 = s25.median()
            if med25 > 0:
                pct_chg = (median_comp - med25) / med25 * 100
                med_delta = f"{pct_chg:+.1f}% vs 2025 ({med25:,.0f})"

    kpi_row([
        {"label": f"Respondents ({selected_currency})", "value": f"{len(work):,}"},
        {"label": "Median compensation",               "value": f"{median_comp:,.0f}", "delta": med_delta},
        {"label": "25th percentile",                   "value": f"{p25:,.0f}", "delta": selected_currency},
        {"label": "75th percentile",                   "value": f"{p75:,.0f}", "delta": selected_currency},
    ])

    insight(
        f"All figures are in {selected_currency}. "
        f"Extreme values (below 5th and above 95th percentile) are excluded. "
        f"n = {len(work):,} respondents after cleaning."
    )

    # ── Compensation distribution ─────────────────────────────────────────────
    st.subheader("Compensation distribution")
    fig = px.histogram(
        work["_comp"],
        nbins=50,
        color_discrete_sequence=[PRIMARY],
        labels={"value": f"Compensation ({selected_currency})", "count": "Respondents"},
    )
    fig.add_vline(
        x=median_comp,
        line_dash="dash",
        line_color=DANGER,
        annotation_text=f"Median: {median_comp:,.0f}",
        annotation_position="top right",
    )
    style_fig(fig, f"Compensation distribution — {selected_currency} (n={len(work):,})", height=360)
    fig.update_layout(showlegend=False, bargap=0.05)
    st.plotly_chart(fig, use_container_width=True)

    divider()

    # ── Salary by role ────────────────────────────────────────────────────────
    if has_col(df, "Role"):
        st.subheader("Compensation by role")
        # `work` is already built from the sidebar-filtered df, so the ranking updates with the filters.
        role_comp = work[["Role", "_comp"]].dropna()
        role_stats = (
            role_comp.groupby("Role")["_comp"]
            .agg(median="median", count="count")
            .reset_index()
        )
        n_roles_all = len(role_stats)
        role_stats = role_stats[role_stats["count"] >= MIN_N_ROLE].sort_values("median", ascending=False)
        if len(role_stats) < 2:
            st.info(
                f"Not enough data: fewer than 2 roles have at least {MIN_N_ROLE} respondents "
                f"in {selected_currency} for the current filters."
            )
        else:
            k = min(TOP_BOTTOM_K, len(role_stats) // 2)
            top_lbl, bot_lbl = f"Top {k}", f"Bottom {k}"
            shown = pd.concat([
                role_stats.head(k).assign(Group=top_lbl),
                role_stats.tail(k).assign(Group=bot_lbl),
            ]).sort_values("median")  # ascending: Plotly draws the first bar at the bottom
            fig = px.bar(
                shown,
                x="median",
                y="Role",
                color="Group",
                orientation="h",
                color_discrete_map={top_lbl: TOP_COLOR, bot_lbl: BOTTOM_COLOR},
                category_orders={"Group": [top_lbl, bot_lbl]},
                hover_data=["count"],
                labels={"median": f"Median compensation ({selected_currency})"},
            )
            fig.update_traces(
                marker_line_width=0,
                hovertemplate="<b>%{y}</b><br>Median: %{x:,.0f}<br>n = %{customdata[0]:,}<extra>%{fullData.name}</extra>",
            )
            style_fig(
                fig,
                f"Top {k} / Bottom {k} roles by median compensation — {selected_currency}",
                height=420,
            )
            fix_hbar_labels(fig, order=shown["Role"].tolist(), value_fmt=",.0f", title_wrap=120)
            fig.update_layout(
                legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1, title_text=""),
                margin=dict(t=fig.layout.margin.t + 24),  # headroom: legend sits between title and plot
            )
            st.plotly_chart(fig, use_container_width=True)
            st.caption(
                f"Roles ranked by median compensation after the sidebar filters. Only roles with at least "
                f"{MIN_N_ROLE} respondents in {selected_currency} are ranked "
                f"({n_roles_all - len(role_stats)} of {n_roles_all} roles excluded for small samples)."
            )

    divider()

    # ── Salary by experience ──────────────────────────────────────────────────
    if has_col(df, "WorkExp"):
        st.subheader("Compensation vs. professional experience")
        exp_comp = work[["WorkExp", "_comp"]].copy()
        exp_comp["WorkExp"] = to_numeric(exp_comp["WorkExp"])
        exp_comp = exp_comp.dropna()
        if not exp_comp.empty:
            fig = px.scatter(
                exp_comp,
                x="WorkExp",
                y="_comp",
                opacity=0.25,
                color_discrete_sequence=[PRIMARY],
                labels={
                    "WorkExp": "Years of professional experience",
                    "_comp": f"Compensation ({selected_currency})",
                },
            )
            # Add a median line by experience year (for years with >= 10 responses)
            med_by_exp = (
                exp_comp.groupby("WorkExp")["_comp"]
                .agg(["median", "count"])
                .reset_index()
            )
            med_by_exp = med_by_exp[med_by_exp["count"] >= 10].sort_values("WorkExp")
            if not med_by_exp.empty:
                fig.add_trace(
                    go.Scatter(
                        x=med_by_exp["WorkExp"],
                        y=med_by_exp["median"],
                        mode="lines+markers",
                        name="Median (n ≥ 10)",
                        line=dict(color=DANGER, width=2.5),
                        marker=dict(size=5),
                    )
                )
            style_fig(fig, f"Experience vs. compensation (n={len(exp_comp):,})", height=400)
            st.plotly_chart(fig, use_container_width=True)
            insight(
                "The red line tracks the median compensation for each year of experience (where n ≥ 10). "
                "Wide scatter at high experience levels reflects differences in role, sector, and location."
            )

    divider()

    # ── Salary by country ─────────────────────────────────────────────────────
    if has_col(df, "Country"):
        st.subheader("Median compensation by country")
        st.caption(f"Only countries with ≥ 20 respondents in {selected_currency} are shown.")
        country_stats = (
            work.groupby("Country")["_comp"]
            .agg(median="median", count="count")
            .reset_index()
        )
        country_stats = (
            country_stats[country_stats["count"] >= 20]
            .sort_values("median", ascending=False)
            .head(25)
        )
        if not country_stats.empty:
            fig = px.bar(
                country_stats.sort_values("median"),
                x="median",
                y="Country",
                orientation="h",
                hover_data={"count": True, "median": ":.0f"},
                color_discrete_sequence=[SECONDARY],
                labels={"median": f"Median ({selected_currency})", "count": "n"},
            )
            style_fig(fig, f"Top 25 countries by median compensation — {selected_currency}", height=max(400, len(country_stats) * 24 + 60))
            fix_hbar_labels(fig)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Not enough data for country comparison in this currency.")

    divider()

    # ── Salary by org size ────────────────────────────────────────────────────
    if has_col(df, "OrgSize"):
        st.subheader("Median compensation by organisation size")
        org_comp = work[["OrgSize", "_comp"]].dropna()
        if not org_comp.empty:
            org_stats = (
                org_comp.groupby("OrgSize")["_comp"]
                .agg(median="median", count="count")
                .reset_index()
            )
            # Natural size order
            size_order = [
                "Just me - I am a freelancer, sole proprietor, etc.",
                "2 to 9 employees", "10 to 19 employees", "20 to 99 employees",
                "100 to 499 employees", "500 to 999 employees",
                "1,000 to 4,999 employees", "5,000 to 9,999 employees",
                "10,000 or more employees",
            ]
            org_stats["OrgSize"] = org_stats["OrgSize"].str.replace(
                "Just me - I am a freelancer, sole proprietor, etc.", "Solo / Freelancer", regex=False
            )
            size_order_short = [
                "Solo / Freelancer", "2 to 9 employees", "10 to 19 employees",
                "20 to 99 employees", "100 to 499 employees", "500 to 999 employees",
                "1,000 to 4,999 employees", "5,000 to 9,999 employees",
                "10,000 or more employees",
            ]
            org_stats["_order"] = org_stats["OrgSize"].map(
                {v: i for i, v in enumerate(size_order_short)}
            )
            org_stats = org_stats.sort_values("_order").dropna(subset=["_order"])
            if not org_stats.empty:
                fig = px.bar(
                    org_stats,
                    x="OrgSize",
                    y="median",
                    hover_data={"count": True, "median": ":.0f"},
                    color_discrete_sequence=["#6366F1"],
                    labels={"OrgSize": "Organisation size", "median": f"Median ({selected_currency})"},
                )
                style_fig(fig, f"Median compensation by org size — {selected_currency}", height=380)
                fig.update_layout(xaxis_tickangle=-28)
                st.plotly_chart(fig, use_container_width=True)

    # ── Data quality expander ──────────────────────────────────────────────────
    with st.expander("Data quality notes"):
        total_comp_rows = df["Compensation"].notna().sum() if has_col(df, "Compensation") else 0
        positive_comp = (to_numeric(df["Compensation"]) > 0).sum() if has_col(df, "Compensation") else 0
        st.markdown(f"""
        | Step | Count |
        |------|-------|
        | Total survey responses | {len(df):,} |
        | With any Compensation response | {total_comp_rows:,} |
        | With positive Compensation value | {positive_comp:,} |
        | In selected currency ({selected_currency}) | {len(work):,} |
        """)
        st.caption(
            "Values below the 5th and above the 95th percentile (within the selected currency) "
            "are excluded to reduce the effect of extreme outliers. Medians are preferred over means "
            "because compensation distributions are typically right-skewed."
        )
