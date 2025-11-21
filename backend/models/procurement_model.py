class ProcurementAnalyzer:

    def __init__(self, df):
        self.df = df

    def detect_overpriced_bids(self, ppra_rates):
        merged = self.df.merge(ppra_rates, on="item", how="left")
        merged["inflate"] = merged["bid_price"] / merged["ppra_rate"]
        return merged[merged["inflate"] > 1.4]

    def detect_unqualified_vendors(self):
        return self.df[self.df["tax_compliant"] == False]

    def detect_missing_docs(self):
        return self.df[self.df["documents_complete"] == False]

    def run_all_checks(self, ppra_rates):
        return {
            "overpriced": self.detect_overpriced_bids(ppra_rates),
            "unqualified": self.detect_unqualified_vendors(),
            "missing_docs": self.detect_missing_docs()
        }
