class ExpenseAnalyzer:

    def __init__(self, df):
        self.df = df

    def detect_duplicate_claims(self):
        return self.df[self.df.duplicated(subset=["staff_id", "date", "purpose"], keep=False)]

    def validate_etims(self, etims_api):
        self.df["valid_invoice"] = self.df["invoice_number"].apply(lambda x: etims_api.validate(x))
        return self.df[self.df["valid_invoice"] == False]

    def per_diem_check(self, src_rates):
        merged = self.df.merge(src_rates, on="destination", how="left")
        return merged[merged["claimed_amount"] > merged["src_rate"]]

    def run_all_checks(self, etims_api, src_rates):
        return {
            "duplicates": self.detect_duplicate_claims(),
            "invalid_invoices": self.validate_etims(etims_api),
            "over_claims": self.per_diem_check(src_rates)
        }
