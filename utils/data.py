"""
Data loading and processing utilities.
Keep these functions simple and reusable across all pages.
"""

from pathlib import Path
import pandas as pd
import streamlit as st


# ── Data loading ─────────────────────────────────────────────────────────────

@st.cache_data(show_spinner="Loading survey data...")
def load_data(path: str) -> pd.DataFrame:
    """Load the survey CSV. Strips column names so there are no hidden spaces."""
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")
    df = pd.read_csv(file_path, low_memory=False)
    df.columns = df.columns.astype(str).str.strip()
    return df


# ── Multi-select helpers ─────────────────────────────────────────────────────

def split_multi(series: pd.Series) -> pd.Series:
    """
    Survey columns with multiple answers are stored as "A;B;C".
    This splits them into one value per row so we can count each answer.
    """
    values = (
        series
        .dropna()
        .astype(str)
        .str.split(";")
        .explode()
        .str.strip()
    )
    # Remove empty strings or literal "nan"
    return values[values.ne("") & values.ne("nan")]


def count_multi(df: pd.DataFrame, column: str, top_n: int = None) -> pd.Series:
    """
    Count how many times each answer appears in a multi-select column.
    Returns a Series sorted descending. Returns empty Series if column missing.
    """
    if column not in df.columns:
        return pd.Series(dtype="int64", name=column)
    counts = split_multi(df[column]).value_counts()
    if top_n:
        return counts.head(top_n)
    return counts


# ── Numeric helpers ──────────────────────────────────────────────────────────

def to_numeric(series: pd.Series) -> pd.Series:
    """
    Safely convert a column to numbers.
    Non-numeric values (like "Less than 1 year") become NaN.
    """
    return pd.to_numeric(series, errors="coerce")


# ── Safe column checker ──────────────────────────────────────────────────────

def has_col(df: pd.DataFrame, col: str) -> bool:
    """Return True if the column exists in the dataframe."""
    return col in df.columns


def available(df: pd.DataFrame, columns: list) -> list:
    """Return only the columns from the list that actually exist."""
    return [c for c in columns if c in df.columns]


# ── Multi-year comparison (2024, 2025, 2026) ─────────────────────────────────

YEARLY_PATHS = {
    2024: "data/survey_2024.csv",
    2025: "data/survey_2025.csv",
    2026: "data/survey_2026.csv",
}

SUMMARY_COLS = {
    "Country", "YearsCode", "AISelect", "JobSat",
    "RemoteWork", "WorkSetting",
    "LanguageHaveWorkedWith", "LanguagesHaveWorkedWith",
    "CompTotal", "Compensation", "Currency",
}


def _normalize_work_setting(series: pd.Series) -> pd.Series:
    """Group survey work-setting answers into Remote, Hybrid, In-person, Flexible."""
    s = series.dropna().astype(str)
    out = pd.Series("Other", index=s.index)
    out[s.str.startswith("Remote")] = "Remote"
    out[s.str.startswith("Hybrid")] = "Hybrid"
    out[s.str.startswith("In-person")] = "In-person"
    out[s.str.startswith("Your choice")] = "Flexible"
    return out


def _clean_years_code(series: pd.Series) -> pd.Series:
    return (
        series.astype(str)
        .str.replace("Less than 1 year", "0", regex=False)
        .str.replace("More than 50 years", "51", regex=False)
        .pipe(to_numeric)
        .dropna()
    )


@st.cache_data(show_spinner="Loading 2024–2026 comparison metrics...")
def load_yearly_comparison() -> dict:
    """
    Load lightweight summary stats from 2024, 2025, and 2026 CSVs.
    Skips any year whose file is missing.
    """
    summary_rows = []
    work_rows = []
    lang_rows = []
    salary_by_year = {}

    for year, path in YEARLY_PATHS.items():
        file_path = Path(path)
        if not file_path.exists():
            continue

        df_y = pd.read_csv(
            file_path,
            usecols=lambda c: str(c).strip() in SUMMARY_COLS,
            low_memory=False,
        )
        df_y.columns = df_y.columns.astype(str).str.strip()

        n_resp = len(df_y)
        n_countries = int(df_y["Country"].nunique()) if "Country" in df_y else None
        med_yc = float(_clean_years_code(df_y["YearsCode"]).median()) if "YearsCode" in df_y else None

        ai_pct = None
        if "AISelect" in df_y:
            ai_ans = df_y["AISelect"].dropna().astype(str)
            if len(ai_ans):
                if year == 2024:
                    users = (ai_ans == "Yes").sum()
                elif year == 2025:
                    users = ai_ans.str.startswith("Yes").sum()
                else:
                    users = (~ai_ans.str.contains(r"don[’']t use AI", case=False, regex=True)).sum()
                ai_pct = round(users / len(ai_ans) * 100, 1)

        med_sat, high_sat_pct = None, None
        if "JobSat" in df_y:
            sat = to_numeric(df_y["JobSat"]).dropna()
            if not sat.empty:
                med_sat = round(float(sat.median()), 1)
                high_sat_pct = round(float((sat >= 7).mean() * 100), 1)

        summary_rows.append({
            "Year": str(year),
            "Respondents": n_resp,
            "Countries": n_countries,
            "Median Years Coding": med_yc,
            "AI Adoption (%)": ai_pct,
            "Median JobSat (0-10)": med_sat,
            "High JobSat 7-10 (%)": high_sat_pct,
        })

        ws_col = "WorkSetting" if "WorkSetting" in df_y else ("RemoteWork" if "RemoteWork" in df_y else None)
        if ws_col:
            ws = _normalize_work_setting(df_y[ws_col])
            ws_pct = (ws.value_counts(normalize=True) * 100).round(1)
            for setting, pct in ws_pct.items():
                work_rows.append({"Year": str(year), "Work Setting": setting, "Share (%)": float(pct)})

        lang_col = "LanguagesHaveWorkedWith" if "LanguagesHaveWorkedWith" in df_y else (
            "LanguageHaveWorkedWith" if "LanguageHaveWorkedWith" in df_y else None
        )
        if lang_col:
            n_lang_resp = int(df_y[lang_col].notna().sum())
            if n_lang_resp > 0:
                l_counts = split_multi(df_y[lang_col]).value_counts().head(12)
                for lang, cnt in l_counts.items():
                    lang_rows.append({
                        "Year": str(year),
                        "Language": lang,
                        "Share (%)": round(float(cnt) / n_lang_resp * 100, 1),
                    })

        comp_col = "Compensation" if "Compensation" in df_y else ("CompTotal" if "CompTotal" in df_y else None)
        if comp_col and "Currency" in df_y:
            sal = df_y[[comp_col, "Currency"]].copy()
            sal["_comp"] = to_numeric(sal[comp_col])
            sal = sal[sal["_comp"].gt(0) & sal["Currency"].notna()]
            sal["_code"] = sal["Currency"].astype(str).str.slice(0, 3)
            salary_by_year[str(year)] = sal[["_code", "_comp"]]

    return {
        "summary": pd.DataFrame(summary_rows),
        "work_setting": pd.DataFrame(work_rows),
        "languages": pd.DataFrame(lang_rows),
        "salary": salary_by_year,
    }
