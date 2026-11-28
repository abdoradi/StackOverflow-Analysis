"""
app.py — entry point for the Stack Overflow Developer Survey 2026 dashboard.

Run with:
    streamlit run app.py
"""

import streamlit as st

from utils.data import load_data
from utils.ui import inject_css, page_header
from sections.overview import show_overview
from sections.tech_stack import show_tech_stack
from sections.ai_revolution import show_ai_revolution
from sections.salary import show_salary
from sections.learning import show_learning
from sections.workplace import show_workplace

# ── Page config must be the FIRST Streamlit call ─────────────────────────────
st.set_page_config(
    page_title="SO Developer Survey 2026",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()

# ── Dataset path ─────────────────────────────────────────────────────────────
# Change this path if you place the CSV file elsewhere.
DATA_PATH = "data/survey_2026.csv"

# ── Load data ─────────────────────────────────────────────────────────────────
try:
    df = load_data(DATA_PATH)
except FileNotFoundError:
    st.error(
        f"Dataset not found at `{DATA_PATH}`. "
        "Place `survey_2026.csv` in `data/`."
    )
    st.stop()
except Exception as exc:
    st.error(f"Could not load dataset: {exc}")
    st.stop()

if df.empty:
    st.warning("The dataset loaded but contains no rows.")
    st.stop()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### Developer Survey 2026")
    st.caption("Stack Overflow · 30,903 respondents")
    st.divider()

    PAGES = {
        "01 — Developer Overview":    "overview",
        "02 — Technology Stack":      "tech",
        "03 — AI Revolution":         "ai",
        "04 — Salary & Career":       "salary",
        "05 — Learning & Community":  "learning",
        "06 — Workplace & Satisfaction": "workplace",
    }

    page_key = st.radio(
        "Navigate to section",
        list(PAGES.keys()),
        label_visibility="collapsed",
    )

    st.divider()

    # ── Global filters ────────────────────────────────────────────────────────
    st.markdown("**Filters**")
    st.caption("Leave empty to include all respondents.")

    filtered_df = df.copy()

    # Employment filter
    if "Employment" in df.columns:
        emp_options = sorted(
            df["Employment"].dropna().astype(str).unique().tolist()
        )
        sel_emp = st.multiselect("Employment", emp_options, default=[])
        if sel_emp:
            filtered_df = filtered_df[
                filtered_df["Employment"].astype(str).isin(sel_emp)
            ]

    # Country filter (top 30 by count)
    if "Country" in df.columns:
        top_countries = (
            df["Country"].dropna().value_counts().head(30).index.tolist()
        )
        sel_country = st.multiselect("Country (top 30)", top_countries, default=[])
        if sel_country:
            filtered_df = filtered_df[
                filtered_df["Country"].astype(str).isin(sel_country)
            ]

    # Work setting filter
    if "WorkSetting" in df.columns:
        ws_options = sorted(
            df["WorkSetting"].dropna().astype(str).unique().tolist()
        )
        sel_ws = st.multiselect("Work setting", ws_options, default=[])
        if sel_ws:
            filtered_df = filtered_df[
                filtered_df["WorkSetting"].astype(str).isin(sel_ws)
            ]

    st.divider()
    n_total = len(df)
    n_filtered = len(filtered_df)
    pct = n_filtered / n_total * 100 if n_total else 0
    st.metric("Responses selected", f"{n_filtered:,}", f"{pct:.0f}% of {n_total:,}")

# ── Route to pages ────────────────────────────────────────────────────────────
page_id = PAGES[page_key]

if page_id == "overview":
    show_overview(filtered_df)
elif page_id == "tech":
    show_tech_stack(filtered_df)
elif page_id == "ai":
    show_ai_revolution(filtered_df)
elif page_id == "salary":
    show_salary(filtered_df)
elif page_id == "learning":
    show_learning(filtered_df)
elif page_id == "workplace":
    show_workplace(filtered_df)
