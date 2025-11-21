# generate_gok_csv_samples.py

import pandas as pd

# ---------------------------
# Sample Budget (GoK style)
# ---------------------------
budget_data = [
    {"item": "Project A", "project_name": "School Construction", "amount": 1000000, "location": "Nairobi", "project_code": "EDU001", "budget_location": "County HQ"},
    {"item": "Project B", "project_name": "Road Rehabilitation", "amount": 2000000, "location": "Mombasa", "project_code": "INF002", "budget_location": "County HQ"}
]

pd.DataFrame(budget_data).to_csv("data/sample_budget.csv", index=False)
print("✅ sample_budget.csv created.")

# ---------------------------
# Sample Tenders (GoK style)
# ---------------------------
tenders_data = [
    {"tender_id": 1, "item": "Project A", "project_name": "School Construction", "amount": 1000000, "bid_price": 950000,
     "tax_compliant": True, "documents_complete": True, "project_code": "EDU001", "tender_location": "Nairobi", "geolocation_match": True,
     "ppra_rate": 1000000, "inflate": 0},
    {"tender_id": 2, "item": "Project B", "project_name": "Road Rehabilitation", "amount": 2000000, "bid_price": 2100000,
     "tax_compliant": True, "documents_complete": True, "project_code": "INF002", "tender_location": "Mombasa", "geolocation_match": True,
     "ppra_rate": 2000000, "inflate": 0}
]

pd.DataFrame(tenders_data).to_csv("data/sample_tenders.csv", index=False)
print("✅ sample_tenders.csv created.")

# ---------------------------
# Sample Expenses (GoK style)
# ---------------------------
expenses_data = [
    {"expense_id": 1, "project_name": "School Construction", "project_code": "EDU001", "staff_id": 101,
     "date": "2025-01-10", "purpose": "Travel to site", "invoice_number": "INV001", "destination": "Nairobi", "claimed_amount": 50000},
    {"expense_id": 2, "project_name": "Road Rehabilitation", "project_code": "INF002", "staff_id": 102,
     "date": "2025-01-15", "purpose": "Materials purchase", "invoice_number": "INV002", "destination": "Mombasa", "claimed_amount": 180000}
]

pd.DataFrame(expenses_data).to_csv("data/sample_expenses.csv", index=False)
print("✅ sample_expenses.csv created.")
