"""
Page 05 — Learning & Community
Question: How do developers learn and share knowledge?

2026 columns used:
  LearnCode, LearnCodeHow, LearnAI, LearnAIHow,
  SOAccount, SOYears, SOChange,
  Answers, AnswersTrust,
  CommunityType, CommunityGap, CommunitySkills,
  KnowledgeQ, KnowledgeSourceAI
"""

import streamlit as st
import plotly.express as px
import pandas as pd

from utils.data import count_multi, has_col
from utils.charts import hbar, donut, heatmap, COLORS
from utils.ui import page_header, kpi_row, insight, divider, col_missing


def show_learning(df: pd.DataFrame):
    page_header(
        "Learning & Community",
        "How do developers learn new skills and participate in the developer community?",
    )

    # ── KPIs ──────────────────────────────────────────────────────────────────
    learned_code = "N/A"
    if has_col(df, "LearnCode"):
        total_lc = df["LearnCode"].notna().sum()
        if total_lc:
            yes_lc = df["LearnCode"].dropna().astype(str).str.contains(
                "Yes", case=False, na=False
            ).sum()
            learned_code = f"{yes_lc / total_lc:.1%}"

    learned_ai = "N/A"
    if has_col(df, "LearnAI"):
        total_ai = df["LearnAI"].notna().sum()
        if total_ai:
            yes_ai = df["LearnAI"].dropna().astype(str).str.contains(
                "Yes", case=False, na=False
            ).sum()
            learned_ai = f"{yes_ai / total_ai:.1%}"

    has_so_acct = "N/A"
    if has_col(df, "SOAccount"):
        total_so = df["SOAccount"].notna().sum()
        if total_so:
            yes_so = df["SOAccount"].dropna().astype(str).str.lower().isin(["yes"]).sum()
            has_so_acct = f"{yes_so / total_so:.1%}"

    kpi_row([
        {"label": "Learned new code skills (past year)", "value": learned_code, "delta": "of respondents"},
        {"label": "Learned AI skills (past year)",       "value": learned_ai,   "delta": "of respondents"},
        {"label": "Have a Stack Overflow account",       "value": has_so_acct,  "delta": "of respondents"},
    ])

    # ── Row 1: How did devs learn to code + learn AI ─────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("How developers learned to code")
        if has_col(df, "LearnCodeHow"):
            lch = count_multi(df, "LearnCodeHow", top_n=12)
            n = df["LearnCodeHow"].notna().sum()
            st.plotly_chart(hbar(lch, f"Learning methods (n={n:,})", top_n=12, color="#2563EB"), use_container_width=True)
        else:
            col_missing("LearnCodeHow")

    with col2:
        st.subheader("How developers learned AI skills")
        if has_col(df, "LearnAIHow"):
            laih = count_multi(df, "LearnAIHow", top_n=12)
            n = df["LearnAIHow"].notna().sum()
            st.plotly_chart(hbar(laih, f"AI learning methods (n={n:,})", top_n=12, color="#7C3AED"), use_container_width=True)
        else:
            col_missing("LearnAIHow")

    insight(
        "Notice the difference between 'general coding' learning paths and 'AI skills' learning paths. "
        "AI skills are increasingly learned on the job and through experimentation."
    )

    divider()

    # ── Row 2: Where devs find answers + trust signals ─────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("First place developers turn for answers")
        if has_col(df, "Answers"):
            ans = count_multi(df, "Answers", top_n=10)
            n = df["Answers"].notna().sum()
            st.plotly_chart(hbar(ans, f"Top answer sources (n={n:,})", top_n=10, color="#F59E0B"), use_container_width=True)
        else:
            col_missing("Answers")

    with col2:
        st.subheader("What makes developers trust an answer")
        if has_col(df, "AnswersTrust"):
            trust = count_multi(df, "AnswersTrust", top_n=10)
            n = df["AnswersTrust"].notna().sum()
            st.plotly_chart(hbar(trust, f"Trust signals (n={n:,})", top_n=10, color="#10B981"), use_container_width=True)
        else:
            col_missing("AnswersTrust")

    divider()

    # ── Stack Overflow usage ───────────────────────────────────────────────────
    st.subheader("Stack Overflow engagement")

    col1, col2 = st.columns(2)

    with col1:
        if has_col(df, "SOYears"):
            so_yrs = df["SOYears"].dropna().astype(str).value_counts()
            # Natural order
            yr_order = [
                "Less than one year", "Between 1 and 3 years", "Between 3 and 5 years",
                "Between 5 and 10 years", "Between 10 and 15 years",
                "More than 15 years, or since Stack Overflow started in 2008",
                "I don't use Stack Overflow",
            ]
            # keep any answer not in the list (at the end) so the chart can never silently go empty
            ordered = [y for y in yr_order if y in so_yrs.index]
            so_yrs = so_yrs.reindex(ordered + [y for y in so_yrs.index if y not in ordered])
            st.plotly_chart(
                donut(so_yrs, f"How long have you used Stack Overflow? (n={so_yrs.sum():,})"),
                use_container_width=True,
            )
        else:
            col_missing("SOYears")

    with col2:
        if has_col(df, "SOChange"):
            so_change = count_multi(df, "SOChange", top_n=10)
            n = df["SOChange"].notna().sum()
            st.plotly_chart(
                hbar(so_change, f"How AI changed SO usage (n={n:,})", top_n=10, color="#EF4444"),
                use_container_width=True,
            )
        else:
            col_missing("SOChange")

    insight(
        "The 'SOChange' question reveals how AI tools are affecting Stack Overflow usage patterns — "
        "are developers using it less because they ask AI instead, or are they using it differently?"
    )

    divider()

    # ── Community participation ────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("How developers participate in communities")
        if has_col(df, "CommunityType"):
            comm_type = count_multi(df, "CommunityType", top_n=12)
            n = df["CommunityType"].notna().sum()
            st.plotly_chart(
                hbar(comm_type, f"Community participation types (n={n:,})", top_n=12, color="#2563EB"),
                use_container_width=True,
            )
        else:
            col_missing("CommunityType")

    with col2:
        st.subheader("Barriers to community participation")
        if has_col(df, "CommunityGap"):
            comm_gap = count_multi(df, "CommunityGap", top_n=12)
            n = df["CommunityGap"].notna().sum()
            st.plotly_chart(
                hbar(comm_gap, f"What prevents participation (n={n:,})", top_n=12, color="#EF4444"),
                use_container_width=True,
            )
        else:
            col_missing("CommunityGap")

    divider()

    # ── What influences skill selection ───────────────────────────────────────
    if has_col(df, "CommunitySkills"):
        st.subheader("What influences which skills developers learn next")
        skills_influence = count_multi(df, "CommunitySkills", top_n=12)
        n = df["CommunitySkills"].notna().sum()
        st.plotly_chart(
            hbar(skills_influence, f"Skill learning influences (n={n:,})", top_n=12, color="#10B981"),
            use_container_width=True,
        )

    # ── Knowledge sources for work ────────────────────────────────────────────
    if has_col(df, "KnowledgeQ"):
        divider()
        st.subheader("Sources used most often for work-related questions")
        kq = count_multi(df, "KnowledgeQ", top_n=15)
        n = df["KnowledgeQ"].notna().sum()
        st.plotly_chart(
            hbar(kq, f"Most-used knowledge sources at work (n={n:,})", top_n=15, color="#7C3AED"),
            use_container_width=True,
        )

    # ── Trust in AI answers ───────────────────────────────────────────────────
    if has_col(df, "KnowledgeSourceAI"):
        divider()
        col1, col2 = st.columns([2, 1])
        with col1:
            st.subheader("Source attribution trust in AI answers")
            kai = df["KnowledgeSourceAI"].dropna().astype(str).value_counts()
            st.plotly_chart(
                hbar(kai, f"How important is source attribution in AI answers? (n={kai.sum():,})", top_n=8),
                use_container_width=True,
            )
        with col2:
            st.markdown("### ")
            insight(
                "Developers who value source attribution in AI answers tend to also verify AI output "
                "before using it. This is a proxy for critical AI adoption."
            )
