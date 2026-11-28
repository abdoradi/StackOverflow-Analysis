"""
Page 06 — Workplace & Job Satisfaction
Question: What makes developers satisfied at work?

2026 columns used:
  JobSat (0-10 numeric scale), JobSatComplacent, JobEase, JobDifficulty,
  ICorPM, OrgSize, Industry, TechBudget,
  WorkExp, WorkSetting, Employment
"""

import streamlit as st
import plotly.express as px
import pandas as pd

from utils.data import to_numeric, has_col
from utils.charts import hbar, donut, style_fig, PRIMARY, SECONDARY
from utils.ui import page_header, kpi_row, insight, divider, col_missing


def show_workplace(df: pd.DataFrame):
    page_header(
        "Workplace & Job Satisfaction",
        "What shapes how developers feel about their work and organisation?",
    )

    # ── KPIs ──────────────────────────────────────────────────────────────────
    # JobSat is a 0–10 numeric rating in the 2026 dataset
    median_sat = "N/A"
    high_sat_rate = "N/A"
    if has_col(df, "JobSat"):
        sat_num = to_numeric(df["JobSat"]).dropna()
        if not sat_num.empty:
            median_sat = f"{sat_num.median():.0f} / 10"
            high_sat_rate = f"{(sat_num >= 7).mean():.1%}"

    n_industries = df["Industry"].nunique() if has_col(df, "Industry") else "N/A"

    kpi_row([
        {"label": "Median job satisfaction",   "value": median_sat,    "delta": "0–10 scale"},
        {"label": "High satisfaction (7–10)",  "value": high_sat_rate, "delta": "of JobSat respondents"},
        {"label": "Industries represented",    "value": str(n_industries)},
        {"label": "Responses in selection",    "value": f"{len(df):,}"},
    ])

    # ── Row 1: Job satisfaction + ease of job ─────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Job satisfaction (0–10 scale)")
        if has_col(df, "JobSat"):
            sat_num = to_numeric(df["JobSat"]).dropna().astype(int)
            sat_counts = sat_num.value_counts().sort_index()

            # Color scores 0-3 rose, 4-6 amber, 7-10 teal
            bar_colors = [
                "#E11D48" if s <= 3 else ("#F59E0B" if s <= 6 else "#0D9488")
                for s in sat_counts.index
            ]
            fig = px.bar(
                x=sat_counts.index.astype(str),
                y=sat_counts.values,
                labels={"x": "Satisfaction score (0 = lowest, 10 = highest)", "y": "Responses"},
            )
            fig.update_traces(marker_color=bar_colors, hovertemplate="Score %{x}: <b>%{y:,}</b><extra></extra>")
            style_fig(fig, f"Job satisfaction distribution (n={len(sat_num):,})", height=350)
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            col_missing("JobSat")

    with col2:
        st.subheader("What made the job easier (past 6 months)")
        if has_col(df, "JobEase"):
            ease = df["JobEase"].dropna().astype(str).value_counts()
            st.plotly_chart(
                hbar(ease, f"Top factor making job easier (n={ease.sum():,})", top_n=10, color="#10B981"),
                use_container_width=True,
            )
        else:
            col_missing("JobEase")

    insight(
        "Job satisfaction is measured on a 0–10 scale (green = 7–10, amber = 4–6, red = 0–3). "
        "The 'job ease' chart shows the single biggest factor that helped each respondent."
    )

    divider()

    # ── Row 2: Job difficulty + complacency ───────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("What made the job harder (past 6 months)")
        if has_col(df, "JobDifficulty"):
            diff = df["JobDifficulty"].dropna().astype(str).value_counts()
            st.plotly_chart(
                hbar(diff, f"Top factor making job harder (n={diff.sum():,})", top_n=10, color="#EF4444"),
                use_container_width=True,
            )
        else:
            col_missing("JobDifficulty")

    with col2:
        st.subheader("Primary driver of complacency at work")
        if has_col(df, "JobSatComplacent"):
            compl = df["JobSatComplacent"].dropna().astype(str).value_counts()
            st.plotly_chart(
                donut(compl, f"Why developers feel complacent (n={compl.sum():,})"),
                use_container_width=True,
            )
        else:
            col_missing("JobSatComplacent")

    divider()

    # ── Satisfaction by org size ──────────────────────────────────────────────
    if has_col(df, "JobSat") and has_col(df, "OrgSize"):
        st.subheader("Job satisfaction by organisation size")
        cross = df[["JobSat", "OrgSize"]].copy()
        cross["JobSat"] = to_numeric(cross["JobSat"])
        cross = cross.dropna()
        if not cross.empty:
            cross["OrgSize"] = cross["OrgSize"].astype(str).str.replace(
                "Just me - I am a freelancer, sole proprietor, etc.", "Solo / Freelancer", regex=False
            )
            stats = (
                cross.groupby("OrgSize")["JobSat"]
                .agg(
                    mean="mean",
                    pct_high=lambda s: (s >= 7).mean() * 100,
                    count="count",
                )
                .reset_index()
            )
            size_order_short = [
                "Solo / Freelancer", "2 to 9 employees", "10 to 19 employees",
                "20 to 99 employees", "100 to 499 employees", "500 to 999 employees",
                "1,000 to 4,999 employees", "5,000 to 9,999 employees",
                "10,000 or more employees",
            ]
            valid_order = [s for s in size_order_short if s in stats["OrgSize"].values]
            stats["_order"] = stats["OrgSize"].map({v: i for i, v in enumerate(valid_order)})
            stats = stats.sort_values("_order").dropna(subset=["_order"])

            fig = px.bar(
                stats,
                x="OrgSize",
                y="pct_high",
                hover_data={"count": True, "mean": ":.2f", "pct_high": ":.1f"},
                color_discrete_sequence=[PRIMARY],
                labels={"pct_high": "% scoring 7–10", "OrgSize": "Organisation size", "count": "n"},
            )
            style_fig(fig, "Share of developers with high job satisfaction (7–10) by org size", height=380)
            fig.update_layout(xaxis_tickangle=-28)
            st.plotly_chart(fig, use_container_width=True)

    divider()

    # ── Satisfaction by work setting ──────────────────────────────────────────
    if has_col(df, "JobSat") and has_col(df, "WorkSetting"):
        st.subheader("Job satisfaction by work setting")
        cross = df[["JobSat", "WorkSetting"]].copy()
        cross["JobSat"] = to_numeric(cross["JobSat"])
        cross = cross.dropna()
        if not cross.empty:
            stats = (
                cross.groupby("WorkSetting")["JobSat"]
                .agg(
                    mean="mean",
                    pct_high=lambda s: (s >= 7).mean() * 100,
                    count="count",
                )
                .reset_index()
                .sort_values("pct_high", ascending=False)
            )
            fig = px.bar(
                stats,
                x="WorkSetting",
                y="pct_high",
                hover_data={"count": True, "mean": ":.2f", "pct_high": ":.1f"},
                color_discrete_sequence=[SECONDARY],
                labels={"pct_high": "% scoring 7–10", "WorkSetting": "Work setting", "count": "n"},
            )
            style_fig(fig, "Share of developers with high job satisfaction (7–10) by work setting", height=360)
            st.plotly_chart(fig, use_container_width=True)

    divider()

    # ── Industry distribution ──────────────────────────────────────────────────
    if has_col(df, "Industry"):
        st.subheader("Industry distribution")
        industry = df["Industry"].dropna().astype(str).value_counts()
        st.plotly_chart(
            hbar(industry, f"Top industries (n={industry.sum():,})", top_n=15, color="#7C3AED"),
            use_container_width=True,
        )

    # ── Tech budget trend ─────────────────────────────────────────────────────
    if has_col(df, "TechBudget"):
        divider()
        col1, col2 = st.columns([2, 1])
        with col1:
            st.subheader("Department tech budget trend")
            budget = df["TechBudget"].dropna().astype(str).value_counts()
            st.plotly_chart(
                donut(budget, f"Budget direction (n={budget.sum():,})"),
                use_container_width=True,
            )
        with col2:
            st.markdown("###")
            insight(
                "The tech budget direction signals organisational confidence in technology investment. "
                "Compare budget trends against job satisfaction to see if investment correlates with morale."
            )
