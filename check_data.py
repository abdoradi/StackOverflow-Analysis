import pandas as pd
for year, f in [(2024,"data/survey_2024.csv"),(2025,"data/survey_2025.csv"),(2026,"data/survey_2026.csv")]:
    df = pd.read_csv(f, low_memory=False)
    print(f"{year}: {df.shape} | cols: {list(df.columns)}")
