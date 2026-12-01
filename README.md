# Stack Overflow Developer Survey 2026 — Interactive Dashboard

- **Code:** https://github.com/abdoradi/StackOverflow-Analysis
- **Live app:** https://stackoverflow-analysis-iti.streamlit.app/

A clean, modern Streamlit dashboard for exploring the Stack Overflow Developer Survey 2026 across six analytical sections, backed by a full analysis notebook.

## Deliverables

| Item | Location |
|------|----------|
| Analysis notebook (executed, outputs saved) | `analysis.ipynb` |
| Streamlit app | `app.py` |
| README (question, key findings, live app link) | `README.md` |
| Live app (Streamlit Community Cloud) | https://stackoverflow-analysis-iti.streamlit.app/ |

## Question

**How is AI reshaping the day-to-day work, learning habits, and job satisfaction of professional developers in 2026, and how do those patterns compare with 2024 and 2025?**

To answer it, the project works through these sub-questions:

1. Who are the developers answering the survey (geography, age, education, employment, experience)?
2. Which technologies do they use today, and which do they want to use next?
3. How widely are AI tools adopted, how do developers feel about them, and how much do they trust the output?
4. What do developers earn, and how does pay vary by role, experience, and country (one currency at a time)?
5. How do developers learn and find answers, and how has AI changed their use of Stack Overflow?
6. How satisfied are developers at work, and what drives that satisfaction?
7. Which of these metrics changed between 2024, 2025, and 2026?

## Key Findings

Figures below come from the executed notebook (`analysis.ipynb`). The 2026 sample has 30,903 respondents.

**Developers and experience**
- The typical respondent is highly experienced: median coding experience is 15 years (mean 17.3).
- Participation has fallen each year: 65,437 respondents in 2024, 49,191 in 2025, and 30,903 in 2026. This may reflect selection bias, so year-over-year comparisons should be read with care.

**Technology stack**
- JavaScript (8,742), SQL (8,237), HTML/CSS (8,211), and Python (8,182) are the most used languages in 2026.
- Interest in newer languages is growing faster than their current usage. The largest gaps between "want to use" and "have used" are Rust (+1,168), Zig (+726), Haskell (+309), and Elixir (+291).
- The most established languages show the largest drop between usage and desire, led by JavaScript (-4,825), HTML/CSS (-4,130), and SQL (-3,725), although they remain widely used.

**AI revolution**
- Sentiment toward AI is mostly positive: 62.0% of respondents are very or somewhat favorable.
- AI adoption rose from 61.8% (2024) to 78.5% (2025). The 2026 survey records AI tool usage differently (see Limitations), so a like-for-like 2026 adoption rate is not reported here.

**Salary and career**
- Among USD respondents (5th to 95th percentile trim, n=3,332), median compensation is $140,000, with a 5th percentile of $7,395 and a 95th percentile of $350,000.
- Median USD compensation has risen steadily: $130,000 (2024), $135,000 (2025), $140,000 (2026).
- EUR (4,106) and USD (3,694) are the two largest currency groups, so salaries are analyzed one currency at a time.

**Workplace and satisfaction**
- Median job satisfaction is 7 out of 10. 67.4% of developers score 7 to 10 and 8.7% score 0 to 3.
- Flexibility matters: developers who choose when to come in report the highest share of high satisfaction (71.0%), while fully in-person developers report the lowest (64.2%). Remote developers sit at 67.0%.
- The share of highly satisfied developers was 67.9% in 2024, 71.6% in 2025, and 67.4% in 2026.

## Limitations

- **2026 AI adoption is not directly comparable with earlier years.** In the 2026 file, every respondent who answered the AI tool question selected at least one AI option, so a naive calculation returns 100%. This reflects how the question was asked and who answered it, not universal adoption. Earlier years are shown for reference only.
- **Compensation is self-reported and trimmed.** Only positive values within the 5th to 95th percentile of a single currency are used, and medians are reported instead of means.
- **Survey data is self-selected.** Results describe respondents, not all developers.

## Dashboard Sections

1. **01 — Developer Overview**: Geography, employment, roles, work setting, education, age, coding experience, and organisation size.
2. **02 — Technology Stack**: Current usage vs. future interest across languages, databases, web frameworks, cloud platforms, IDEs, testing tools, AI coding agents, and LLM vendors.
3. **03 — AI Revolution**: AI adoption, sentiment, trust in AI outputs, complexity handling, usefulness across work areas, workflow integration, top agents/LLMs, and costly AI mistakes.
4. **04 — Salary & Career**: Single-currency compensation analysis (distribution, role, experience, country, organisation size) with outlier trimming and sample size reporting.
5. **05 — Learning & Community**: Learning paths for code and AI, answer sources, trust signals, Stack Overflow engagement, and community participation barriers.
6. **06 — Workplace & Satisfaction**: 0–10 job satisfaction distribution, factors making work easier/harder, complacency drivers, satisfaction by org size and work setting, industries, and tech budgets.

## Project Structure

```text
StackOverflow_2026/
├── analysis.ipynb          # Full executed analysis (outputs saved)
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
├── data/
│   ├── survey_2026.csv
│   ├── survey_2025.csv
│   └── survey_2024.csv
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

To re-run the notebook, open `analysis.ipynb` from the project root (so the `data/` paths resolve) and run all cells.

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
