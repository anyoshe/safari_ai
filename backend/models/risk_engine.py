import pandas as pd

class CrossChannelEngine:

    def correlate_budget_procurement(self, budgets, tenders):
        return pd.merge(budgets, tenders, on="project_code", how="inner")

    def detect_project_mismatch(self, merged):
        return merged[merged["budget_location"] != merged["tender_location"]]

    def link_travel_to_tender(self, tenders, expenses):
        merged = pd.merge(tenders, expenses, on="project_code", how="inner")
        return merged[merged["geolocation_match"] == False]

    def compute_risk_score(self, df):
        df["risk"] = df.apply(lambda row:
            (row["inflation_rate"] * 0.4) +
            (row["docs_missing"] * 0.3) +
            (row["invalid_invoice"] * 0.3),
            axis=1)
        return df
