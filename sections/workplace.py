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
import plotly.graph_objects as go
import pandas as pd

from utils.data import to_numeric, has_col
from utils.charts import hbar, donut, style_fig, fix_hbar_labels, WORK_SETTING_SHORT, PRIMARY, SECONDARY
from utils.ui import page_header, kpi_row, insight, divider, col_missing

# Job-satisfaction bands on the 0–10 JobSat scale (same bands as the score histogram above)
SAT_BANDS = [  # (label, colour, text colour)
    ("Satisfied (7–10)", "#0F766E", "#FFFFFF"),
    ("Neutral (4–6)", "#F59E0B", "#0F172A"),
    ("Dissatisfied (0–3)", "#BE123C", "#FFFFFF"),
]
MIN_N_SAT = 100  # a work-setting group with fewer respondents is flagged as a small sample


def _satisfaction_by_setting(df: pd.DataFrame) -> pd.DataFrame:
    """Per work setting: n, mean, and the share of respondents in each satisfaction band."""
    cross = df[["JobSat", "WorkSetting"]].copy()
    cross["JobSat"] = to_numeric(cross["JobSat"])
    cross = cross.dropna()
    if cross.empty:
        return pd.DataFrame()
    stats = (
        cross.groupby("WorkSetting")["JobSat"]
        .agg(
            n="count",
            mean="mean",
            sat=lambda s: (s >= 7).mean() * 100,
            neu=lambda s: ((s >= 4) & (s < 7)).mean() * 100,
            dis=lambda s: (s < 4).mean() * 100,
        )
        .reset_index()
    )
    stats["short"] = stats["WorkSetting"].map(lambda w: WORK_SETTING_SHORT.get(w, w))
    stats["small"] = stats["n"] < MIN_N_SAT
    return stats.sort_values("sat", ascending=False).reset_index(drop=True)


def _satisfaction_headline(stats: pd.DataFrame) -> str:
    """One-sentence takeaway computed from the data (small-sample groups are never named)."""
    ok = stats[~stats["small"]]
    if len(ok) == 0:
        return f"Too few responses to compare work settings (every group has fewer than {MIN_N_SAT})."
    if len(ok) == 1:
        r = ok.iloc[0]
        return f"Only {r['short']} has enough responses to report: {r['sat']:.0f}% rate their job 7–10 (n={r['n']:,})."
    best, worst = ok.iloc[0], ok.iloc[-1]
    gap = best["sat"] - worst["sat"]
    if gap < 2:
        return (
            f"Job satisfaction is about the same in every work setting: "
            f"{worst['sat']:.0f}–{best['sat']:.0f}% rate their job 7–10."
        )
    return (
        f"{best['short']} is the most satisfying work setting: {best['sat']:.0f}% rate their job 7–10, "
        f"{gap:.0f} points above {worst['short']} ({worst['sat']:.0f}%)."
    )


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
            if sat_counts.empty:
                st.info("No job-satisfaction responses in the current selection.")
            else:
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
        stats = _satisfaction_by_setting(df)
        if stats.empty:
            st.info("No job-satisfaction responses with a work setting in the current selection.")
        else:
            overall = (
                to_numeric(df.loc[df["WorkSetting"].notna(), "JobSat"]).dropna().ge(7).mean() * 100
            )
            insight(_satisfaction_headline(stats))

            # y-axis label carries n and the small-sample flag; highest satisfaction ends up on top
            stats["label"] = [
                f"{r.short} (n={r.n:,})" + (" ⚠ small sample" if r.small else "")
                for r in stats.itertuples()
            ]
            plot_df = stats.sort_values("sat", ascending=True)
            fig = go.Figure()
            for (name, colour, text_colour), col in zip(SAT_BANDS, ["sat", "neu", "dis"]):
                vals = plot_df[col].tolist()
                fig.add_trace(go.Bar(
                    name=name,
                    orientation="h",
                    x=vals,
                    y=plot_df["label"].tolist(),
                    marker=dict(color=colour, opacity=[0.45 if s else 1 for s in plot_df["small"]]),
                    text=[f"{v:.0f}%" if v >= 5 else "" for v in vals],
                    textposition="inside",
                    insidetextanchor="middle",
                    textfont=dict(size=13, color=text_colour),
                    customdata=list(zip(plot_df["WorkSetting"], plot_df["n"], plot_df["mean"])),
                    hovertemplate=(
                        "<b>%{customdata[0]}</b><br>" + name + ": <b>%{x:.1f}%</b><br>"
                        "n = %{customdata[1]:,} · mean score %{customdata[2]:.1f}/10<extra></extra>"
                    ),
                ))
            # dashed reference: share satisfied among all respondents with a work setting
            fig.add_vline(x=overall, line_dash="dash", line_color="#0F172A", line_width=2)
            fig.add_trace(go.Scatter(
                x=[None], y=[None], mode="lines",
                line=dict(color="#0F172A", dash="dash", width=2),
                name=f"All: {overall:.0f}% satisfied",
            ))
            style_fig(fig, "Satisfaction bands by work setting", height=420)
            fig.update_layout(barmode="stack", uniformtext=dict(minsize=12, mode="show"))
            fix_hbar_labels(fig, value_fmt=None, order=plot_df["label"].tolist(), wrap=24, shorten=False)
            fig.update_xaxes(
                range=[0, 100], tickvals=[0, 25, 50, 75, 100],
                ticktext=["0%", "25%", "50%", "75%", "100%"], showgrid=False, title_text="",
            )
            fig.update_layout(
                legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="left", x=0, title_text=""),
                margin=dict(b=fig.layout.margin.b + 40),  # room for the legend under the axis
            )
            st.plotly_chart(fig, use_container_width=True)
            st.caption(
                "Satisfied = 7–10, neutral = 4–6, dissatisfied = 0–3 on the 0–10 job-satisfaction scale. "
                f"Settings are sorted by % satisfied. ⚠ / faded bars = fewer than {MIN_N_SAT} responses "
                "(read with caution; never used in the headline)."
            )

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
