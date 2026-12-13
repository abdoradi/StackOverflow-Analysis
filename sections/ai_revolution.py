"""
Page 03 — AI Revolution
Question: How is AI changing software development?

2026 columns used:
  AISelect, AIFreq_1..4, AIDaily, AISentiment, AIComplex, AITrust,
  AIWorkCurrentlyUse, AIWorkExpectMore, AIWorkExpectLess,
  AICodeAgentHaveWorkedWith, LLMHaveWorkedWith,
  Disruption, AIAvoid, AIUse, AITry, AIToolSwitch,
  AIImpact_1..7, AISat_1..7
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from utils.data import count_multi, has_col, load_yearly_comparison
from utils.charts import hbar, donut, heatmap, COLORS, PRIMARY, SECONDARY, ACCENT, _base_layout
from utils.ui import page_header, kpi_row, insight, divider, col_missing


# Sub-labels for the matrix questions AIImpact and AISat
WORK_AREAS = {
    "AIImpact_1": "Design",
    "AIImpact_2": "Implementation",
    "AIImpact_3": "Review",
    "AIImpact_4": "Debugging/Refactoring",
    "AIImpact_5": "Documentation",
    "AIImpact_6": "Architecture exploration",
    "AIImpact_7": "Communication",
}

SAT_AREAS = {
    "AISat_1": "Design",
    "AISat_2": "Implementation",
    "AISat_3": "Review",
    "AISat_4": "Debugging/Refactoring",
    "AISat_5": "Documentation",
    "AISat_6": "Architecture exploration",
    "AISat_7": "Communication",
}


def _ai_usage_rate(df: pd.DataFrame) -> str:
    """
    Calculate the % of respondents who use at least one AI tool in AISelect.
    In 2026, non-users select "I don’t use AI tools"; everyone else selects one
    or more AI tool categories.
    """
    if not has_col(df, "AISelect"):
        return "N/A"
    answers = df["AISelect"].dropna().astype(str)
    total = len(answers)
    if total == 0:
        return "N/A"
    non_users = answers.str.contains(r"don[’']t use AI", case=False, regex=True, na=False).sum()
    return f"{(total - non_users) / total:.1%}"


def _matrix_heatmap(df: pd.DataFrame, col_map: dict, title: str):
    """
    For matrix questions where each column is a Likert-scale answer for one sub-topic,
    build a heatmap of answer distribution per sub-topic.
    """
    avail = {k: v for k, v in col_map.items() if has_col(df, k)}
    if not avail:
        return None

    rows = []
    for col, label in avail.items():
        counts = df[col].dropna().astype(str).value_counts()
        for answer, n in counts.items():
            rows.append({"Topic": label, "Answer": answer, "Count": n})

    if not rows:
        return None

    matrix_df = pd.DataFrame(rows)
    pivot = matrix_df.pivot_table(index="Topic", columns="Answer", values="Count", fill_value=0)

    # Order Likert answers logically if possible
    likert_order = [
        "Very useful", "Useful", "Somewhat useful", "Not useful",
        "Very satisfied", "Satisfied", "Neutral", "Dissatisfied", "Very dissatisfied",
        "Strongly agree", "Agree", "Neutral", "Disagree", "Strongly disagree",
        "Excellent", "Good", "Okay", "Bad", "Terrible",
    ]
    ordered_cols = [c for c in likert_order if c in pivot.columns]
    rest_cols = [c for c in pivot.columns if c not in ordered_cols]
    pivot = pivot[ordered_cols + rest_cols]

    return heatmap(pivot, title)


def show_ai_revolution(df: pd.DataFrame):
    page_header(
        "AI Revolution",
        "How are developers using, trusting, and thinking about AI tools in 2026?",
    )

    usage_rate = _ai_usage_rate(df)

    # ── KPIs ──────────────────────────────────────────────────────────────────
    # Count respondents who answered AISelect
    n_ai_resp = df["AISelect"].notna().sum() if has_col(df, "AISelect") else "N/A"
    # Sentiment favorable rate
    pos_sent = "N/A"
    if has_col(df, "AISentiment"):
        sent_answers = df["AISentiment"].dropna().astype(str)
        if len(sent_answers) > 0:
            positive = sent_answers.isin(["Very favorable", "Somewhat favorable"]).sum()
            pos_sent = f"{positive / len(sent_answers):.1%}"

    yearly_summary = load_yearly_comparison()["summary"]
    ai_delta = "exclude 'I don't use AI tools'"
    if not yearly_summary.empty and "2025" in yearly_summary["Year"].values and usage_rate != "N/A":
        prev_ai = yearly_summary.loc[yearly_summary["Year"] == "2025", "AI Adoption (%)"].iloc[0]
        if pd.notna(prev_ai):
            cur_val = float(usage_rate.rstrip("%"))
            ai_delta = f"{cur_val - prev_ai:+.1f} pts vs 2025 ({prev_ai:.1f}%)"

    kpi_row([
        {"label": "AI tool users (AISelect)",      "value": usage_rate, "delta": ai_delta},
        {"label": "Responded to AI questions",     "value": f"{n_ai_resp:,}" if isinstance(n_ai_resp, int) else n_ai_resp},
        {"label": "Favorable sentiment",           "value": pos_sent, "delta": "Very or Somewhat favorable"},
    ])

    insight(
        "AI use rate = respondents who selected at least one AI tool in AISelect ÷ all who answered AISelect. "
        "Favorable sentiment = respondents selecting 'Very favorable' or 'Somewhat favorable' ÷ all AISentiment answers."
    )

    # ── Row 1: AI adoption + sentiment ───────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("AI tool adoption")
        if has_col(df, "AISelect"):
            ai_sel = count_multi(df, "AISelect")
            st.plotly_chart(
                donut(ai_sel, f"Do you use AI tools at work? (n={df['AISelect'].notna().sum():,})"),
                use_container_width=True,
            )
        else:
            col_missing("AISelect")

    with col2:
        st.subheader("Attitude toward AI")
        if has_col(df, "AISentiment"):
            sent = df["AISentiment"].dropna().astype(str).value_counts()
            st.plotly_chart(
                hbar(sent, f"Developer attitude toward AI (n={sent.sum():,})", top_n=8),
                use_container_width=True,
            )
        else:
            col_missing("AISentiment")

    divider()

    # ── Row 2: Trust + complexity ─────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Trust in AI output")
        if has_col(df, "AITrust"):
            trust = df["AITrust"].dropna().astype(str).value_counts()
            st.plotly_chart(
                hbar(trust, f"How much do you trust AI output? (n={trust.sum():,})", top_n=8),
                use_container_width=True,
            )
        else:
            col_missing("AITrust")

    with col2:
        st.subheader("AI handling of complex tasks")
        if has_col(df, "AIComplex"):
            complex_counts = df["AIComplex"].dropna().astype(str).value_counts()
            st.plotly_chart(
                donut(complex_counts, f"How well does AI handle complexity? (n={complex_counts.sum():,})"),
                use_container_width=True,
            )
        else:
            col_missing("AIComplex")

    divider()

    # ── AI usefulness heatmap ─────────────────────────────────────────────────
    st.subheader("AI usefulness by work area")
    st.caption("Developers rated how useful AI is for each type of work task (design, debugging, documentation, etc.).")
    fig = _matrix_heatmap(df, WORK_AREAS, "AI usefulness across work areas")
    if fig:
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("AIImpact matrix columns not available in this dataset.")

    divider()

    # ── AI workflow integration ───────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Current AI workflow integration")
        if has_col(df, "AIWorkCurrentlyUse"):
            cur = count_multi(df, "AIWorkCurrentlyUse")
            st.plotly_chart(
                hbar(cur, f"Tasks currently using AI (n={df['AIWorkCurrentlyUse'].notna().sum():,})", top_n=12, color="#2563EB"),
                use_container_width=True,
            )
        else:
            col_missing("AIWorkCurrentlyUse")

    with col2:
        st.subheader("Expected AI expansion next year")
        if has_col(df, "AIWorkExpectMore"):
            more = count_multi(df, "AIWorkExpectMore")
            st.plotly_chart(
                hbar(more, f"Tasks where more AI is expected (n={df['AIWorkExpectMore'].notna().sum():,})", top_n=12, color="#10B981"),
                use_container_width=True,
            )
        else:
            col_missing("AIWorkExpectMore")

    divider()

    # ── Top AI coding agents ───────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Most used AI coding agents")
        if has_col(df, "AICodeAgentHaveWorkedWith"):
            agents = count_multi(df, "AICodeAgentHaveWorkedWith", top_n=15)
            n = df["AICodeAgentHaveWorkedWith"].notna().sum()
            st.plotly_chart(hbar(agents, f"AI coding agents used (n={n:,})", top_n=15, color="#7C3AED"), use_container_width=True)
        else:
            col_missing("AICodeAgentHaveWorkedWith")

    with col2:
        st.subheader("Most used LLM vendors")
        if has_col(df, "LLMHaveWorkedWith"):
            llms = count_multi(df, "LLMHaveWorkedWith", top_n=15)
            n = df["LLMHaveWorkedWith"].notna().sum()
            st.plotly_chart(hbar(llms, f"LLM vendors used (n={n:,})", top_n=15, color="#F59E0B"), use_container_width=True)
        else:
            col_missing("LLMHaveWorkedWith")

    divider()

    # ── AI mistakes / disruptions ──────────────────────────────────────────────
    if has_col(df, "Disruption"):
        st.subheader("AI mistakes that cost developers time")
        disrupt = count_multi(df, "Disruption", top_n=12)
        n = df["Disruption"].notna().sum()
        st.plotly_chart(
            hbar(disrupt, f"Costly AI mistakes reported (n={n:,})", top_n=12, color="#EF4444"),
            use_container_width=True,
        )
        insight(
            "These are the AI-related mistakes developers say have cost them the most time. "
            "High counts here indicate areas where AI tools are still unreliable."
        )

    divider()

    # ── Avoidance of AI ───────────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Why developers avoid AI")
        if has_col(df, "AIAvoid"):
            avoid = df["AIAvoid"].dropna().astype(str).value_counts()
            st.plotly_chart(
                hbar(avoid, f"Reasons for avoiding AI tools (n={avoid.sum():,})", top_n=8),
                use_container_width=True,
            )
        else:
            col_missing("AIAvoid")

    with col2:
        st.subheader("Organisation's AI approach")
        if has_col(df, "AITry"):
            approach = df["AITry"].dropna().astype(str).value_counts()
            # Long answers don't fit a donut legend (they ran off the chart), so use wrapped horizontal bars.
            st.plotly_chart(
                hbar(approach, f"How organisations approach AI (n={approach.sum():,})", top_n=8, color="#0D9488"),
                use_container_width=True,
            )
        else:
            col_missing("AITry")
