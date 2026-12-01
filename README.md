# Stack Overflow Developer Survey 2026 — Interactive Dashboard

- **Code:** https://github.com/abdoradi/StackOverflow-Analysis
- **Live app:** https://stackoverflow-analysis-iti.streamlit.app/

A clean, modern Streamlit dashboard for exploring the Stack Overflow Developer Survey 2026 across six analytical sections:

1. **01 — Developer Overview**: Geography, employment, roles, work setting, education, age, coding experience, and organisation size.
2. **02 — Technology Stack**: Current usage vs. future interest across languages, databases, web frameworks, cloud platforms, IDEs, testing tools, AI coding agents, and LLM vendors.
3. **03 — AI Revolution**: AI adoption, sentiment, trust in AI outputs, complexity handling, usefulness across work areas, workflow integration, top agents/LLMs, and costly AI mistakes.
4. **04 — Salary & Career**: Single-currency compensation analysis (distribution, role, experience, country, organisation size) with outlier trimming and sample size reporting.
5. **05 — Learning & Community**: Learning paths for code and AI, answer sources, trust signals, Stack Overflow engagement, and community participation barriers.
6. **06 — Workplace & Satisfaction**: 0–10 job satisfaction distribution, factors making work easier/harder, complacency drivers, satisfaction by org size and work setting, industries, and tech budgets.

## Project Structure

```text
StackOverflow_2026/
├── app.py                  # Entry point, sidebar navigation, global filters
├── sections/
│   ├── __init__.py
│   ├── overview.py         # 01 — Developer Overview
│   ├── tech_stack.py       # 02 — Technology Stack
│   ├── ai_revolution.py    # 03 — AI Revolution
│   ├── salary.py           # 04 — Salary & Career
│   ├── learning.py         # 05 — Learning & Community
│   └── workplace.py        # 06 — Workplace & Satisfaction
├── utils/
│   ├── __init__.py
│   ├── data.py             # CSV loading, multi-select splitting, safe numeric conversion
│   ├── charts.py           # Shared Plotly chart builders with consistent styling
│   └── ui.py               # CSS theme, KPI cards, page headers, insight boxes
├── Survey/
│   └── packages/2026/
│       └── survey_results_public.csv
├── requirements.txt
└── README.md
```

## Setup & Run (Windows — Git Bash)

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/Scripts/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the dashboard
streamlit run app.py
```

If you are using PowerShell instead of Git Bash:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Dataset

The dashboard loads trimmed, GitHub-friendly (<100 MiB) CSVs from `data/`:
- `data/survey_2026.csv` (~50 MB, 66 columns used by the 2026 dashboard)
- `data/survey_2025.csv` (~5.4 MB, 8 columns for multi-year comparison)
- `data/survey_2024.csv` (~6.7 MB, 8 columns for multi-year comparison)

## Analytical Notes

- **Missing values**: Never drops rows globally; each chart uses the valid responses for its own columns.
- **Multi-select responses**: Semicolon-separated answers (`A;B;C`) are split and counted accurately.
- **Currency isolation**: Compensation is never compared across different currencies. Select one currency at a time (defaults to USD).
- **Outliers & skewness**: Compensation uses medians and percentiles (25th/75th) instead of means, and trims values outside the 5th–95th percentile within the selected currency.
- **Sample sizes**: Every chart displays its valid respondent count (`n=...`), and group comparisons enforce minimum sample thresholds (e.g., `n >= 20`).
- **Missing-column safety**: If a column is absent, the affected chart displays a friendly notice instead of crashing.
