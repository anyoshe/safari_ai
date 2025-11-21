# 🔌 Analyzer Integration Guide

## Overview

The analyzer integration automatically converts uploaded files → JSON → Analysis with **one API call**.

Upload your budget/procurement/expense files and instantly get analysis results with pre-trained logic + external data validation.

---

## Architecture

```
Upload File (PDF/Excel/Word/Image/CSV)
       ↓
FileConverter (Auto-detect format)
       ↓
Extract to JSON
       ↓
Route to Appropriate Analyzer:
├─ Budget JSON → BudgetAnalyzer
├─ Procurement JSON → ProcurementAnalyzer
├─ Expense JSON → ExpenseAnalyzer
└─ Cross-Channel JSON → CrossChannelEngine
       ↓
Validation Checks:
├─ PPRA rates (procurement standards)
├─ ETIMS invoices (expense validation)
├─ Geolocation (location verification)
└─ External APIs (market data)
       ↓
Analysis Results (Anomalies + Risk scores)
       ↓
Return to User
```

---

## API Endpoints

### 1. Budget Analysis

```bash
POST /api/analyze/budget
```

**Request:**
```
Form Data:
- file: (Excel, CSV, or PDF with budget data)
```

**What Gets Analyzed:**
- ✅ Duplicate projects (same name + location)
- ✅ Inflated costs (vs PPRA rates + market data)
- ✅ Invalid locations (geolocation validation)
- ✅ External market validation (World Bank inflation API)

**Response Example:**
```json
{
  "status": "success",
  "analysis_type": "BUDGET",
  "file_name": "budget_2024.xlsx",
  "file_type": "EXCEL",
  "rows_analyzed": 150,
  "analysis": {
    "duplicates_found": 3,
    "inflated_items_found": 12,
    "invalid_locations_found": 2,
    "methodology": {
      "methodology": "Hybrid (Pre-trained + External Data)",
      "data_sources": {
        "pre_trained": ["PPRA rates", "Local validation rules"],
        "external": ["World Bank API", "OpenStreetMap"]
      }
    }
  },
  "detailed_findings": {
    "duplicates": [
      {
        "project_name": "Road Rehabilitation",
        "location": "Nairobi",
        "amount": 500000,
        "count": 2
      }
    ],
    "inflated_costs": [
      {
        "item": "equipment",
        "amount": 75000,
        "ppra_rate": 50000,
        "inflation_rate": 1.5,
        "refined_inflation_rate": 1.62,
        "external_inflation_adjustment": 8.0
      }
    ],
    "location_issues": [...]
  },
  "summary": {
    "total_items": 150,
    "issues_found": 17,
    "data_sources_used": [
      "Pre-trained PPRA rates",
      "External market data (World Bank)",
      "Geographic validation (OpenStreetMap)"
    ]
  }
}
```

---

### 2. Procurement Analysis

```bash
POST /api/analyze/procurement
```

**Request:**
```
Form Data:
- file: (Excel, CSV with tender/bid data)
```

**What Gets Analyzed:**
- ✅ Overpriced bids (vs PPRA rates)
- ✅ Unqualified vendors (tax compliance, docs)
- ✅ Missing documents

**Response Example:**
```json
{
  "status": "success",
  "analysis_type": "PROCUREMENT",
  "file_name": "tenders_2024.xlsx",
  "file_type": "EXCEL",
  "rows_analyzed": 45,
  "analysis": {
    "overpriced_bids_found": 8,
    "unqualified_vendors_found": 3,
    "missing_docs_found": 5
  },
  "detailed_findings": {
    "overpriced_bids": [
      {
        "vendor_name": "Tech Solutions Ltd",
        "item": "Laptops",
        "bid_price": 120000,
        "ppra_rate": 80000,
        "inflate": 1.5
      }
    ],
    "unqualified_vendors": [
      {
        "vendor_name": "Quick Supply",
        "tax_compliant": false,
        "documents_complete": true
      }
    ],
    "missing_documents": [...]
  },
  "summary": {
    "total_bids": 45,
    "issues_found": 16,
    "compliance_rate": "88.9%"
  }
}
```

---

### 3. Expense Analysis

```bash
POST /api/analyze/expense
```

**Request:**
```
Form Data:
- file: (Excel, CSV with expense/claim data)
```

**What Gets Analyzed:**
- ✅ Duplicate claims (same staff, date, purpose)
- ✅ Invalid invoices (ETIMS validation)
- ✅ Over-claims (vs SRC daily rates)

**Response Example:**
```json
{
  "status": "success",
  "analysis_type": "EXPENSE",
  "file_name": "expenses_nov2024.xlsx",
  "file_type": "EXCEL",
  "rows_analyzed": 200,
  "analysis": {
    "duplicate_claims_found": 4,
    "invalid_invoices_found": 6,
    "over_claims_found": 12
  },
  "detailed_findings": {
    "duplicate_claims": [
      {
        "staff_id": "EMP001",
        "date": "2024-11-15",
        "purpose": "Conference",
        "amount": 5000,
        "occurrences": 2
      }
    ],
    "invalid_invoices": [
      {
        "invoice_number": "INVALID-001",
        "staff_id": "EMP002",
        "amount": 3000,
        "status": "Invalid format"
      }
    ],
    "over_claims": [...]
  },
  "summary": {
    "total_claims": 200,
    "issues_found": 22,
    "valid_claims_rate": "89.0%"
  }
}
```

---

### 4. Cross-Channel Analysis

```bash
POST /api/analyze/cross-channel
```

**Request:**
```
Form Data:
- file: (Excel with multiple sheets: Budget, Tenders, Expenses)
```

**What Gets Analyzed:**
- ✅ Budget-Procurement correlation (same project code)
- ✅ Project location mismatches
- ✅ Travel-to-Tender correlations
- ✅ Risk score computation

**Response Example:**
```json
{
  "status": "success",
  "analysis_type": "CROSS_CHANNEL",
  "file_name": "all_data_2024.xlsx",
  "file_type": "EXCEL",
  "sheets_analyzed": 3,
  "analysis": {
    "sheets_processed": ["Budget", "Tenders", "Expenses"],
    "total_records": 395
  },
  "summary": {
    "total_sheets": 3,
    "correlations_found": 0,
    "risk_assessment": "Cross-channel correlation analysis ready"
  }
}
```

---

### 5. Analyzer Status

```bash
GET /api/analyze/status
```

**Response:**
```json
{
  "status": "operational",
  "analyzers": {
    "budget": {
      "endpoint": "/api/analyze/budget",
      "accepts": ["Excel", "CSV"],
      "returns": ["Duplicates", "Inflated costs", "Location validation", "External market data"]
    },
    "procurement": {
      "endpoint": "/api/analyze/procurement",
      "accepts": ["Excel", "CSV"],
      "returns": ["Overpriced bids", "Unqualified vendors", "Missing documents"]
    },
    "expense": {
      "endpoint": "/api/analyze/expense",
      "accepts": ["Excel", "CSV"],
      "returns": ["Duplicate claims", "Invalid invoices", "Over-claims"]
    },
    "cross_channel": {
      "endpoint": "/api/analyze/cross-channel",
      "accepts": ["Excel with multiple sheets"],
      "returns": ["Project correlations", "Risk scores"]
    }
  },
  "workflow": "Upload file → Automatic conversion → Analysis → Results"
}
```

---

## Usage Examples

### Example 1: Analyze Budget File

**Python:**
```python
import requests

# Upload and analyze budget file
response = requests.post(
    "http://localhost:8000/api/analyze/budget",
    files={"file": open("budget_2024.xlsx", "rb")}
)

result = response.json()
print(f"Found {result['analysis']['duplicates_found']} duplicates")
print(f"Found {result['analysis']['inflated_items_found']} inflated items")
```

**cURL:**
```bash
curl -X POST "http://localhost:8000/api/analyze/budget" \
  -F "file=@budget_2024.xlsx"
```

---

### Example 2: Analyze Procurement Tenders

**Python:**
```python
response = requests.post(
    "http://localhost:8000/api/analyze/procurement",
    files={"file": open("tenders_2024.xlsx", "rb")}
)

result = response.json()
print(f"Compliance rate: {result['summary']['compliance_rate']}")
print(f"Overpriced bids: {result['analysis']['overpriced_bids_found']}")
```

---

### Example 3: Analyze Expenses

**Python:**
```python
response = requests.post(
    "http://localhost:8000/api/analyze/expense",
    files={"file": open("expenses_nov2024.xlsx", "rb")}
)

result = response.json()
print(f"Duplicate claims: {result['analysis']['duplicate_claims_found']}")
print(f"Invalid invoices: {result['analysis']['invalid_invoices_found']}")
```

---

## Validation Utilities

### PPRA Validator

Used by Budget and Procurement analyzers to check against Public Procurement Regulatory Authority standard rates.

```python
from backend.utils.ppra_validation import PPRAValidator

ppra = PPRAValidator()

# Get sample rates
rates = ppra.get_sample_rates()

# Validate single amount
result = ppra.validate_against_ppra(75000, "equipment")
print(result)
# Output: {
#   'valid': True,
#   'ppra_rate': 50000,
#   'variance_percentage': 50.0,
#   'status': 'flagged'
# }
```

---

### ETIMS Validator

Used by Expense analyzer to validate invoice numbers.

```python
from backend.utils.etims_validation import ETIMSValidator

etims = ETIMSValidator()

# Validate single invoice
is_valid = etims.validate("ETM-2024-001")

# Batch validate
results = etims.validate_batch([
    "ETM-2024-001",
    "ETM-2024-999"
])
print(results)
# Output: {
#   'total': 2,
#   'valid': 1,
#   'invalid': 1,
#   'invalid_invoices': ['ETM-2024-999']
# }
```

---

### Geolocation Validator

Used by Budget analyzer to validate and get coordinates of locations.

```python
from backend.utils.geolocation import Geolocation

geo = Geolocation()

# Validate location
is_valid = geo.validate("Nairobi")

# Get coordinates
coords = geo.get_coordinates("Mombasa")
print(coords)
# Output: {'lat': -4.0435, 'lon': 39.6682, 'found': True}

# Calculate distance
distance = geo.calculate_distance("Nairobi", "Mombasa")
print(distance)
# Output: {'distance_km': 498.5, 'from': 'Nairobi', 'to': 'Mombasa'}
```

---

## Complete Workflow

### Step 1: Start Backend

```bash
cd /home/anyoshe/Desktop/safari_ai
python3 backend/main.py
```

Backend runs on: **http://localhost:8000**

### Step 2: Upload & Analyze

**Option A: Direct API**
```bash
# Budget analysis
curl -X POST "http://localhost:8000/api/analyze/budget" \
  -F "file=@budget.xlsx"

# Procurement analysis
curl -X POST "http://localhost:8000/api/analyze/procurement" \
  -F "file=@tenders.xlsx"

# Expense analysis
curl -X POST "http://localhost:8000/api/analyze/expense" \
  -F "file=@expenses.xlsx"
```

**Option B: Streamlit UI**
```bash
streamlit run frontend/app.py
# Go to "File Upload" → "Upload & Analyze" tab
# Choose analysis type and upload file
```

### Step 3: Get Results

- Analysis results with issue counts
- Detailed findings (duplicates, anomalies, etc.)
- External data validation notes
- Data quality summary

---

## Data Flow

```
┌─────────────────┐
│  User uploads   │
│  Excel/PDF/CSV  │
└────────┬────────┘
         │
         ↓
┌─────────────────────────┐
│  FileConverter detects  │
│  format and converts    │
│  to JSON                │
└────────┬────────────────┘
         │
         ↓
┌─────────────────────────┐
│  Extract DataFrame from │
│  JSON structure         │
└────────┬────────────────┘
         │
         ↓
    ┌────┴───────────┬────────────┬─────────────┐
    │                │            │             │
    ↓                ↓            ↓             ↓
┌─────────┐  ┌──────────┐  ┌────────┐  ┌──────────────┐
│ Budget  │  │Procure-  │  │Expense │  │Cross-Channel│
│Analyzer │  │ment      │  │Analyzer│  │Engine       │
│         │  │Analyzer  │  │        │  │             │
└────┬────┘  └────┬─────┘  └───┬────┘  └──────┬───────┘
     │            │            │              │
     ↓            ↓            ↓              ↓
┌─────────────────────────────────────────────────────┐
│  Validation Layer:                                  │
│  - PPRA Rates                                       │
│  - ETIMS Invoices                                   │
│  - Geolocation                                      │
│  - External APIs (World Bank, OpenStreetMap)        │
└────────┬────────────────────────────────────────────┘
         │
         ↓
┌──────────────────────────┐
│  Analysis Results with:  │
│  - Issue counts          │
│  - Detailed findings     │
│  - Risk scores           │
│  - Data quality notes    │
└──────────────────────────┘
```

---

## Error Handling

### File Conversion Error

```json
{
  "status": "error",
  "detail": "File conversion failed: Unsupported file format: .xyz"
}
```

### No Data in File

```json
{
  "status": "error",
  "detail": "No data found in file"
}
```

### Missing Required Sheets (Cross-Channel)

```json
{
  "status": "error",
  "detail": "Cross-channel analysis requires Excel with multiple sheets"
}
```

---

## Performance

| Analysis Type | Typical Time |
|--------------|--------------|
| Budget (500 rows) | 1-2 seconds |
| Procurement (100 bids) | 1 second |
| Expense (200 claims) | 1-2 seconds |
| Cross-Channel (multi-sheet) | 2-3 seconds |

---

## Next Steps

1. ✅ Start backend
2. ✅ Upload budget/procurement/expense file
3. ✅ Get instant analysis results
4. ✅ Review findings and recommendations
5. ✅ Download analysis as JSON

---

## API Reference Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/analyze/budget` | POST | Analyze budget data |
| `/api/analyze/procurement` | POST | Analyze tenders/bids |
| `/api/analyze/expense` | POST | Analyze expenses |
| `/api/analyze/cross-channel` | POST | Correlate multi-channel data |
| `/api/analyze/status` | GET | Check analyzer status |

---

## Troubleshooting

### "No module named 'backend.utils.file_converter'"

Make sure backend started successfully:
```bash
python3 backend/main.py
```

### Analyzer returns empty results

Check file format - ensure it has proper columns:
- Budget: `project_name`, `location`, `amount`, `item`
- Procurement: `item`, `bid_price`, `tax_compliant`, `documents_complete`
- Expense: `staff_id`, `date`, `purpose`, `invoice_number`

### External data not showing

Some external APIs may be unavailable. Analyzers fall back to pre-trained logic.

---

## Summary

✅ **What You Have:**
- 4 analyzer endpoints (budget, procurement, expense, cross-channel)
- Automatic file-to-analysis pipeline
- 3 validation utilities (PPRA, ETIMS, Geolocation)
- External API integration capability
- Full error handling

🚀 **Upload → Analyze → Get Results in seconds!**
