"""
Page 01 — Developer Overview
Question: Who are the developers participating in the survey?

Dataset columns used (2026):
  Age, Country, Education, Employment, WorkSetting, YearsCode, WorkExp,
  Role, OrgSize, Gender, ICorPM
"""

import streamlit as st
import plotly.express as px
import pandas as pd

from utils.data import count_multi, to_numeric, has_col, load_yearly_comparison
from utils.charts import (
    hbar, donut, treemap, fix_hbar_labels, style_fig,
    WORK_SETTING_SHORT, WORK_SETTING_COLORS, COLORS, PRIMARY, SECONDARY,
)
from utils.ui import page_header, kpi_row, insight, divider, col_missing


def show_overview(df: pd.DataFrame):
    page_header(
        "Developer Overview",
        "Who are the developers participating in the 2026 Stack Overflow survey?",
    )

    # ── KPIs ──────────────────────────────────────────────────────────────────
    n_countries = df["Country"].nunique() if has_col(df, "Country") else "N/A"
    n_roles = df["Role"].nunique() if has_col(df, "Role") else "N/A"

    # Years coding median (handle text like "Less than 1 year", "More than 50 years")
    yc_median = "N/A"
    if has_col(df, "YearsCode"):
        yc = (
            df["YearsCode"]
            .astype(str)
            .str.replace("Less than 1 year", "0", regex=False)
            .str.replace("More than 50 years", "51", regex=False)
            .pipe(to_numeric)
            .dropna()
        )
        if not yc.empty:
            yc_median = f"{yc.median():.0f} yrs"

    yearly = load_yearly_comparison()
    summary_df = yearly["summary"]
    prev_2025 = summary_df[summary_df["Year"] == "2025"]
    resp_delta = None
    if not prev_2025.empty:
        n_2025 = int(prev_2025["Respondents"].iloc[0])
        diff_pct = (len(df) - n_2025) / n_2025 * 100
        resp_delta = f"{diff_pct:+.1f}% vs 2025 ({n_2025:,})"

    kpi_row([
        {"label": "Responses in selection", "value": f"{len(df):,}", "delta": resp_delta},
        {"label": "Countries represented",  "value": str(n_countries)},
        {"label": "Distinct roles",          "value": str(n_roles)},
        {"label": "Median coding experience","value": yc_median},
    ])

    if len(summary_df) >= 2:
        with st.expander("Multi-year comparison: 2024 vs 2025 vs 2026 (Overall Survey)", expanded=True):
            c1, c2 = st.columns(2)
            with c1:
                fig_resp = px.bar(
                    summary_df,
                    x="Year",
                    y="Respondents",
                    text="Respondents",
                    color="Year",
                    color_discrete_sequence=["#94A3B8", "#64748B", PRIMARY],
                    labels={"Respondents": "Total Respondents", "Year": ""},
                )
                fig_resp.update_traces(texttemplate="%{text:,}", textposition="outside")
                style_fig(fig_resp, "Survey participation (2024–2026)", height=320)
                fig_resp.update_layout(showlegend=False, yaxis_range=[0, summary_df["Respondents"].max() * 1.18])
                st.plotly_chart(fig_resp, use_container_width=True)

            with c2:
                ws_df = yearly["work_setting"]
                if not ws_df.empty:
                    fig_ws = px.bar(
                        ws_df,
                        x="Year",
                        y="Share (%)",
                        color="Work Setting",
                        barmode="group",
                        color_discrete_sequence=COLORS,
                        labels={"Share (%)": "% of respondents", "Year": ""},
                    )
                    style_fig(fig_ws, "Work setting shift (2024–2026)", height=320)
                    st.plotly_chart(fig_ws, use_container_width=True)

            c3, c4 = st.columns(2)
            with c3:
                if summary_df["AI Adoption (%)"].notna().any():
                    fig_ai = px.line(
                        summary_df,
                        x="Year",
                        y="AI Adoption (%)",
                        markers=True,
                        text="AI Adoption (%)",
                        color_discrete_sequence=[SECONDARY],
                    )
                    fig_ai.update_traces(
                        line=dict(width=3),
                        marker=dict(size=10),
                        texttemplate="%{text:.1f}%",
                        textposition="top center",
                    )
                    style_fig(fig_ai, "AI tool adoption rate % (2024–2026)", height=310)
                    fig_ai.update_layout(yaxis_range=[0, 105])
                    st.plotly_chart(fig_ai, use_container_width=True)

            with c4:
                lang_df = yearly["languages"]
                if not lang_df.empty:
                    top8 = (
                        lang_df[lang_df["Year"] == lang_df["Year"].max()]
                        .sort_values("Share (%)", ascending=False)
                        .head(8)["Language"]
                        .tolist()
                    )
                    lang_top = lang_df[lang_df["Language"].isin(top8)]
                    fig_lang = px.line(
                        lang_top,
                        x="Year",
                        y="Share (%)",
                        color="Language",
                        markers=True,
                        color_discrete_sequence=COLORS,
                    )
                    style_fig(fig_lang, "Top 8 languages — % of respondents (2024–2026)", height=310)
                    st.plotly_chart(fig_lang, use_container_width=True)

            st.caption(
                "Note: Multi-year charts compare the full unfiltered survey datasets for 2024, 2025, and 2026. "
                "Rates are normalized as % of valid respondents per year so different sample sizes remain comparable."
            )
        divider()

    # ── Row 1: Country map + Employment ──────────────────────────────────────
    col1, col2 = st.columns([3, 2])

    with col1:
        st.subheader("Geographic distribution")
        if has_col(df, "Country"):
            country_counts = df["Country"].dropna().value_counts().reset_index()
            country_counts.columns = ["Country", "Responses"]
            fig = px.choropleth(
                country_counts,
                locations="Country",
                locationmode="country names",
                color="Responses",
                color_continuous_scale="Blues",
                title=f"Responses by country (n={country_counts['Responses'].sum():,})",
            )
            style_fig(fig, f"Responses by country (n={country_counts['Responses'].sum():,})", height=360)
            fig.update_layout(
                coloraxis_colorbar=dict(title="Responses", thickness=12),
                geo=dict(
                    showframe=False,
                    showcoastlines=True,
                    coastlinecolor="#CBD5E1",
                    bgcolor="rgba(0,0,0,0)",
                    landcolor="#F1F5F9",
                ),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            col_missing("Country")

    with col2:
        st.subheader("Employment status")
        if has_col(df, "Employment"):
            emp_counts = df["Employment"].dropna().astype(str).value_counts()
            # Shorten long labels
            emp_counts.index = emp_counts.index.str.replace(
                "Employed, full-time", "Full-time", regex=False
            ).str.replace(
                "Employed, part-time", "Part-time", regex=False
            ).str.replace(
                "Independent contractor, freelancer, or self-employed",
                "Freelancer/Self-employed", regex=False
            )
            st.plotly_chart(donut(emp_counts, f"Employment (n={emp_counts.sum():,})"), use_container_width=True)
        else:
            col_missing("Employment")

    divider()

    # ── Row 2: Role + Work setting ────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Current roles")
        if has_col(df, "Role"):
            role_counts = df["Role"].dropna().astype(str).value_counts()
            st.plotly_chart(hbar(role_counts, f"Top roles (n={role_counts.sum():,})", top_n=12), use_container_width=True)
        else:
            col_missing("Role")

    with col2:
        st.subheader("Work setting")
        if has_col(df, "WorkSetting"):
            ws_counts = df["WorkSetting"].dropna().astype(str).value_counts()
            if ws_counts.empty:
                st.info("No work-setting responses in the current selection.")
            else:
                st.plotly_chart(
                    treemap(
                        ws_counts,
                        f"Remote / hybrid / on-site (n={ws_counts.sum():,})",
                        short_labels=WORK_SETTING_SHORT,
                        color_map=WORK_SETTING_COLORS,
                    ),
                    use_container_width=True,
                )
        else:
            col_missing("WorkSetting")

    insight(
        "Work setting distribution reveals how many developers are remote vs. in-office. "
        "Filter by country in the sidebar to compare remote work adoption by region."
    )

    divider()

    # ── Row 3: Education + Age ────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Education level")
        if has_col(df, "Education"):
            edu_counts = df["Education"].dropna().astype(str).value_counts()
            # Shorten labels for readability
            edu_counts.index = (
                edu_counts.index
                .str.replace("Bachelor's degree", "Bachelor's", regex=False)
                .str.replace("Master's degree", "Master's", regex=False)
                .str.replace("Professional degree", "Professional deg.", regex=False)
                .str.replace("Some college/university study without earning a degree", "Some college (no degree)", regex=False)
                .str.replace("Secondary school", "High school", regex=False)
                .str.replace("Associate degree", "Associate", regex=False)
                .str.replace("Primary/elementary school", "Primary school", regex=False)
            )
            st.plotly_chart(hbar(edu_counts, f"Education background (n={edu_counts.sum():,})"), use_container_width=True)
        else:
            col_missing("Education")

    with col2:
        st.subheader("Age distribution")
        if has_col(df, "Age"):
            age_counts = df["Age"].dropna().astype(str).value_counts()
            # Sort age brackets naturally
            age_order = [
                "Under 18 years old", "18-24 years old", "25-34 years old",
                "35-44 years old", "45-54 years old", "55-64 years old",
                "65 years or older", "Prefer not to say",
            ]
            age_counts = age_counts.reindex(
                [a for a in age_order if a in age_counts.index]
            ).dropna()
            if age_counts.empty:
                st.info("No age responses in the current selection.")
            else:
                fig = px.bar(
                    x=age_counts.values,
                    y=age_counts.index,
                    orientation="h",
                    color_discrete_sequence=[PRIMARY],
                    labels={"x": "Responses", "y": ""},
                )
                style_fig(fig, f"Age distribution (n={age_counts.sum():,})", height=360)
                fix_hbar_labels(fig)
                st.plotly_chart(fig, use_container_width=True)
        else:
            col_missing("Age")

    divider()

    # ── Row 4: Years coding histogram + IC vs PM ──────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Coding experience")
        if has_col(df, "YearsCode"):
            yc = (
                df["YearsCode"]
                .astype(str)
                .str.replace("Less than 1 year", "0", regex=False)
                .str.replace("More than 50 years", "51", regex=False)
                .pipe(to_numeric)
                .dropna()
            )
            if not yc.empty:
                fig = px.histogram(
                    yc,
                    nbins=30,
                    color_discrete_sequence=[PRIMARY],
                    labels={"value": "Years coding", "count": "Responses"},
                )
                style_fig(fig, f"Years of coding experience (n={len(yc):,})", height=360)
                fig.update_layout(showlegend=False, bargap=0.06)
                fig.update_xaxes(title="Years coding")
                fig.update_yaxes(title="Responses")
                st.plotly_chart(fig, use_container_width=True)
        else:
            col_missing("YearsCode")

    with col2:
        st.subheader("Individual contributor vs. manager")
        if has_col(df, "ICorPM"):
            ic_counts = df["ICorPM"].dropna().astype(str).value_counts()
            st.plotly_chart(donut(ic_counts, f"IC vs. manager (n={ic_counts.sum():,})"), use_container_width=True)
        else:
            col_missing("ICorPM")

    divider()

    # ── Org size ──────────────────────────────────────────────────────────────
    if has_col(df, "OrgSize"):
        st.subheader("Organisation size")
        org_counts = df["OrgSize"].dropna().astype(str).value_counts()
        # Natural order
        org_order = [
            "Just me - I am a freelancer, sole proprietor, etc.",
            "2 to 9 employees", "10 to 19 employees", "20 to 99 employees",
            "100 to 499 employees", "500 to 999 employees",
            "1,000 to 4,999 employees", "5,000 to 9,999 employees",
            "10,000 or more employees",
        ]
        org_counts = org_counts.reindex(
            [o for o in org_order if o in org_counts.index]
        ).dropna()
        # Shorten labels
        org_counts.index = (
            org_counts.index
            .str.replace("Just me - I am a freelancer, sole proprietor, etc.", "Solo / Freelancer", regex=False)
        )
        if org_counts.empty:
            st.info("No organisation-size responses in the current selection.")
        else:
            fig = px.bar(
                x=org_counts.index,
                y=org_counts.values,
                color_discrete_sequence=[SECONDARY],
                labels={"x": "Organisation size", "y": "Responses"},
            )
            style_fig(fig, f"Organisation size breakdown (n={org_counts.sum():,})", height=360)
            fig.update_layout(xaxis_tickangle=-25)
            st.plotly_chart(fig, use_container_width=True)
