# test_brain_ai.py

import pandas as pd
from backend.brain.agent import SafariBrainAI

brain = SafariBrainAI()

def run_test(
    instruction,
    budget=None,
    tenders=None,
    expenses=None,
    ppra_rates=None,
    geolocator=None,
    src_rates=None,
    etims_api=None
):
    """
    Test SafariBrainAI with optional data tables and rates.
    """
    # Convert lists of dicts to DataFrames
    budget_df = pd.DataFrame(budget) if budget else None
    tender_df = pd.DataFrame(tenders) if tenders else None
    expense_df = pd.DataFrame(expenses) if expenses else None

    # Determine intent
    intent = brain.understand_intent(instruction)

    # Run the corresponding analysis
    if intent == "budget":
        result = brain.run_budget_analysis(budget_df, ppra_rates, geolocator)
    elif intent == "procurement":
        result = brain.run_procurement_analysis(tender_df, ppra_rates)
    elif intent == "expense":
        result = brain.run_expense_analysis(expense_df, etims_api, src_rates)
    elif intent == "cross":
        result = brain.run_cross_analysis(budget_df, tender_df, expense_df)
    else:
        result = {"summary": "Unknown instruction", "raw": {}}

    # Print results
    print(f"\n=== Instruction: {instruction} ===")
    print("Summary:", result.get("summary"))
    print("Raw Data:", result.get("raw"))

if __name__ == "__main__":
    # ---------------------------
    # Sample budget data with both 'item' and 'project_name'
    # ---------------------------
    sample_budget = [
        {"item": "Project A", "project_name": "Project A", "amount": 1000, "location": "Nairobi", "project_code": "A", "budget_location": "Nairobi"},
        {"item": "Project B", "project_name": "Project B", "amount": 2000, "location": "Mombasa", "project_code": "B", "budget_location": "Mombasa"}
    ]

    # ---------------------------
    # Sample tenders with both 'item' and 'project_name'
    # ---------------------------
    sample_tenders = [
        {"tender_id": 1, "item": "Project A", "project_name": "Project A", "amount": 950, "bid_price": 950, "tax_compliant": True, "documents_complete": True, "project_code": "A", "tender_location": "Nairobi", "geolocation_match": True},
        {"tender_id": 2, "item": "Project B", "project_name": "Project B", "amount": 2100, "bid_price": 2100, "tax_compliant": True, "documents_complete": True, "project_code": "B", "tender_location": "Mombasa", "geolocation_match": True}
    ]

    # ---------------------------
    # Sample expenses (project_name only)
    # ---------------------------
    sample_expenses = [
        {"expense_id": 1, "project_name": "Project A", "project_code": "A", "staff_id": 101, "date": "2025-11-01", "purpose": "Travel", "invoice_number": "INV001", "destination": "Nairobi", "claimed_amount": 500},
        {"expense_id": 2, "project_name": "Project B", "project_code": "B", "staff_id": 102, "date": "2025-11-02", "purpose": "Supplies", "invoice_number": "INV002", "destination": "Mombasa", "claimed_amount": 1800}
    ]

    # ---------------------------
    # Dummy PPRA rates for budget/procurement
    # ---------------------------
    dummy_ppra_rates = pd.DataFrame([
        {"item": "Project A", "ppra_rate": 1500},
        {"item": "Project B", "ppra_rate": 2500}
    ])

    # ---------------------------
    # Dummy SRC rates and ETIMS API for expenses
    # ---------------------------
    dummy_src_rates = pd.DataFrame([
        {"destination": "Nairobi", "src_rate": 1000},
        {"destination": "Mombasa", "src_rate": 500}
    ])

    # Dummy ETIMS API mock
    class DummyETIMS:
        def validate(self, invoice_number):
            # Treat any non-empty invoice number as valid
            return bool(invoice_number and str(invoice_number).strip())

    dummy_etims_api = DummyETIMS()

    # Simple dummy geolocator for tests
    class DummyGeolocator:
        def validate(self, loc):
            # Basic validation: treat non-empty strings as valid
            return bool(loc and str(loc).strip())

    dummy_geolocator = DummyGeolocator()

    # ---------------------------
    # Run all tests
    # ---------------------------
    run_test(
        "Analyze this budget",
        budget=sample_budget,
        ppra_rates=dummy_ppra_rates,
        geolocator=dummy_geolocator
    )

    run_test(
        "Check these tenders",
        tenders=sample_tenders,
        ppra_rates=dummy_ppra_rates
    )

    run_test(
        "Audit expenses",
        expenses=sample_expenses,
        etims_api=dummy_etims_api,
        src_rates=dummy_src_rates
    )

    run_test(
        "Cross-check all channels",
        budget=sample_budget,
        tenders=sample_tenders,
        expenses=sample_expenses,
        ppra_rates=dummy_ppra_rates,
        src_rates=dummy_src_rates,
        etims_api=dummy_etims_api,
        geolocator=dummy_geolocator
    )
