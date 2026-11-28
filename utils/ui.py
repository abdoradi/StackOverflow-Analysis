"""
Shared UI components: unified light theme CSS, page headers, KPI cards, and callouts.
"""

import streamlit as st


GLOBAL_CSS = """
<style>
    /* Typography & canvas */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        color: #0F172A;
    }

    .stApp {
        background-color: #F8FAFC;
    }

    .block-container {
        padding-top: 1.75rem;
        padding-bottom: 3rem;
        max-width: 1380px;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }
    section[data-testid="stSidebar"] * {
        color: #0F172A;
    }
    section[data-testid="stSidebar"] .stRadio > div {
        gap: 0.25rem;
    }
    section[data-testid="stSidebar"] .stRadio label {
        padding: 0.45rem 0.75rem;
        border-radius: 8px;
        transition: background-color 0.15s ease;
        font-size: 0.9rem;
        font-weight: 500;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background-color: #F1F5F9;
    }

    /* Page header */
    .page-hero {
        background: linear-gradient(135deg, #FFFFFF 0%, #F1F5F9 100%);
        border: 1px solid #E2E8F0;
        border-left: 4px solid #2563EB;
        border-radius: 12px;
        padding: 1.15rem 1.4rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    .page-hero h1 {
        font-size: 1.55rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0 0 0.25rem 0;
        letter-spacing: -0.02em;
    }
    .page-hero p {
        color: #475569;
        font-size: 0.95rem;
        margin: 0;
    }

    /* KPI cards */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 3px solid #2563EB;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        height: 100%;
    }
    .kpi-label {
        color: #64748B;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.45rem;
    }
    .kpi-value {
        color: #0F172A;
        font-size: 1.7rem;
        font-weight: 700;
        line-height: 1.1;
        letter-spacing: -0.02em;
    }
    .kpi-delta {
        color: #64748B;
        font-size: 0.8rem;
        margin-top: 0.35rem;
    }

    /* Insight callout */
    .insight-box {
        background: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-left: 4px solid #2563EB;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        margin: 0.6rem 0 1.1rem 0;
        color: #1E3A8A;
        font-size: 0.9rem;
        line-height: 1.45;
    }

    /* Subheaders */
    h3, .stSubheader {
        color: #0F172A !important;
        font-weight: 600 !important;
        letter-spacing: -0.01em;
    }

    /* Divider */
    hr.thin {
        border: none;
        border-top: 1px solid #E2E8F0;
        margin: 1.4rem 0;
    }

    /* Chart containers */
    .stPlotlyChart {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 0.5rem 0.5rem 0.25rem 0.5rem;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
</style>
"""


def inject_css():
    """Apply the global theme CSS."""
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def page_header(title: str, subtitle: str):
    """Render a clean hero header for the current section."""
    st.markdown(
        f"""
        <div class="page-hero">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_row(cards: list[dict]):
    """Display a row of KPI cards with label, value, and optional delta."""
    cols = st.columns(len(cards))
    for col, card in zip(cols, cards):
        delta_html = (
            f'<div class="kpi-delta">{card["delta"]}</div>'
            if card.get("delta")
            else ""
        )
        col.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">{card['label']}</div>
                <div class="kpi-value">{card['value']}</div>
                {delta_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)


def insight(text: str):
    """Render a highlighted analytical observation."""
    st.markdown(
        f'<div class="insight-box"><strong>Key takeaway:</strong> {text}</div>',
        unsafe_allow_html=True,
    )


def col_missing(col: str):
    """Show a soft notice when a column is not in this dataset."""
    st.info(f"Column `{col}` is not available in this dataset.")


def divider():
    st.markdown('<hr class="thin">', unsafe_allow_html=True)
