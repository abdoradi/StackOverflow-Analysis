"""
Page 02 — Technology & Developer Stack
Question: What technologies do developers use and want to use?

2026 column naming convention:
  LanguagesHaveWorkedWith / LanguagesWantToWorkWith
  DatabasesHaveWorkedWith / DatabasesWantToWorkWith
  WebFrameworkHaveWorkedWith / WebFrameworkWantToWorkWith
  CloudPlatHaveWorkedWith / CloudPlatWantToWorkWith
  DevIDEHaveWorkedWith / DevIDEWantToWorkWith
  CodeTestHaveWorkedWith / CodeTestWantToWorkWith
  CommPlatHaveWorkedWith / CommPlatWantToWorkWith
"""

import streamlit as st
import pandas as pd

from utils.data import count_multi, has_col
from utils.charts import hbar, dumbbell, COLORS
from utils.ui import page_header, kpi_row, insight, divider, col_missing


# Map of display label → (HaveWorkedWith column, WantToWorkWith column)
TECH_CATEGORIES = {
    "Programming Languages": (
        "LanguagesHaveWorkedWith",
        "LanguagesWantToWorkWith",
    ),
    "Databases": (
        "DatabasesHaveWorkedWith",
        "DatabasesWantToWorkWith",
    ),
    "Web Frameworks": (
        "WebFrameworkHaveWorkedWith",
        "WebFrameworkWantToWorkWith",
    ),
    "Cloud Platforms": (
        "CloudPlatHaveWorkedWith",
        "CloudPlatWantToWorkWith",
    ),
    "IDEs & Code Editors": (
        "DevIDEHaveWorkedWith",
        "DevIDEWantToWorkWith",
    ),
    "Testing Tools": (
        "CodeTestHaveWorkedWith",
        "CodeTestWantToWorkWith",
    ),
    "Community & Collab Platforms": (
        "CommPlatHaveWorkedWith",
        "CommPlatWantToWorkWith",
    ),
    "AI Coding Agents": (
        "AICodeAgentHaveWorkedWith",
        "AICodeAgentWantToUseNext6Months",
    ),
    "LLM Vendors": (
        "LLMHaveWorkedWith",
        "LLMWantToWorkWith",
    ),
}


def _get_counts(df, col_have, col_want, top_n=20):
    """Return (have_counts, want_counts) as Series."""
    have = count_multi(df, col_have) if col_have and has_col(df, col_have) else pd.Series(dtype=int)
    want = count_multi(df, col_want) if col_want and has_col(df, col_want) else pd.Series(dtype=int)
    return have, want


def show_tech_stack(df: pd.DataFrame):
    page_header(
        "Technology & Developer Stack",
        "What technologies do developers use today, and what do they want to use next?",
    )

    # ── Category selector ─────────────────────────────────────────────────────
    category = st.selectbox(
        "Choose a technology category",
        list(TECH_CATEGORIES.keys()),
        help="Switch between technology types using this dropdown.",
    )
    col_have, col_want = TECH_CATEGORIES[category]

    have_counts, want_counts = _get_counts(df, col_have, col_want)

    if have_counts.empty and want_counts.empty:
        st.warning(
            f"No data found for **{category}**. "
            f"Expected columns: `{col_have}` and/or `{col_want}`."
        )
        return

    # ── KPIs ──────────────────────────────────────────────────────────────────
    n_have_respondents = df[col_have].dropna().shape[0] if has_col(df, col_have) else 0
    n_want_respondents = df[col_want].dropna().shape[0] if has_col(df, col_want) else 0

    kpi_row([
        {"label": "Distinct technologies used",   "value": f"{len(have_counts):,}"},
        {"label": "Respondents (used)",           "value": f"{n_have_respondents:,}"},
        {"label": "Distinct technologies desired","value": f"{len(want_counts):,}"},
        {"label": "Respondents (desired)",        "value": f"{n_want_respondents:,}"},
    ])

    # ── Side-by-side bars ─────────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Most used")
        if have_counts.empty:
            col_missing(col_have)
        else:
            st.plotly_chart(
                hbar(have_counts, f"Have worked with — top 15 (n={n_have_respondents:,})", top_n=15, color="#2563EB"),
                use_container_width=True,
            )

    with col2:
        st.subheader("Most desired")
        if want_counts.empty:
            col_missing(col_want)
        else:
            st.plotly_chart(
                hbar(want_counts, f"Want to work with — top 15 (n={n_want_respondents:,})", top_n=15, color="#10B981"),
                use_container_width=True,
            )

    # ── Dumbbell chart: usage vs desire ──────────────────────────────────────
    if not have_counts.empty and not want_counts.empty:
        divider()
        st.subheader("Current usage vs. future desire")
        insight(
            "The dumbbell chart shows technologies where developers want MORE or LESS adoption. "
            "A large gap between the two dots means high demand that isn't yet matched by real-world usage."
        )

        # Align on common technologies
        combined = pd.DataFrame({
            "Currently used": have_counts,
            "Want to use":    want_counts,
        }).fillna(0)

        # Sort by desired to surface growing technologies
        combined = combined.sort_values("Want to use", ascending=False).head(20).reset_index()
        combined.columns = ["Technology", "Currently used", "Want to use"]

        fig = dumbbell(
            combined,
            label_col="Technology",
            left_col="Currently used",
            right_col="Want to use",
            title="Current usage vs. desired adoption (top 20 by desire)",
            left_name="Have worked with",
            right_name="Want to work with",
        )
        st.plotly_chart(fig, use_container_width=True)

        # ── Interest gap table ────────────────────────────────────────────────
        with st.expander("View full interest-gap table"):
            combined["Interest gap"] = combined["Want to use"] - combined["Currently used"]
            combined = combined.sort_values("Interest gap", ascending=False)
            st.dataframe(combined, use_container_width=True, hide_index=True)
            st.caption(
                "Interest gap = (want to use count) − (have worked with count). "
                "Positive = growing demand. Negative = decline expected."
            )
