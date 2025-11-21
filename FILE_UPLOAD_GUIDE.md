# 📤 File Upload & Conversion System

## Overview

Convert ANY file format (PDF, Word, Excel, Images, CSV) into **JSON-structured data** that SAFARI AI can analyze intelligently.

---

## What It Does

### ✅ Supported File Formats

| Format | Extension | What Gets Extracted | Use Case |
|--------|-----------|-------------------|----------|
| **PDF** | `.pdf` | Text from all pages + metadata | Reports, budgets, invoices, policies |
| **Word** | `.docx`, `.doc` | Paragraphs, tables, styles | Documents, procurement docs |
| **Excel** | `.xlsx`, `.xls` | All sheets as records, with column names | Budgets, expense sheets, data tables |
| **Images** | `.jpg`, `.png`, `.bmp`, `.tiff` | OCR text extraction + metadata | Invoices, receipts, scanned documents |
| **CSV** | `.csv` | All rows and columns + data types | Data tables, exports from systems |

---

## How It Works

### Process Flow

```
User File Upload
       ↓
FileConverter.convert_file()
       ↓
Format Detection (PDF/Word/Excel/Image/CSV)
       ↓
Format-Specific Extraction:
├─ PDF → PyPDF2 (extract text page-by-page)
├─ Word → python-docx (extract paragraphs & tables)
├─ Excel → pandas + openpyxl (extract all sheets as records)
├─ Image → Pillow + pytesseract (OCR + metadata)
└─ CSV → pandas (extract rows + columns)
       ↓
Structured JSON Output
       ↓
Analysis (Budget/Procurement/Expense/Cross-Channel)
       ↓
Results
```

---

## API Endpoints

### 1. Upload Single File

```bash
POST /api/upload/single
```

**Request:**
```
Form Data:
- file: (multipart file upload)
```

**Response:**
```json
{
  "status": "success",
  "message": "File converted successfully",
  "file": {
    "status": "success",
    "file_name": "budget.xlsx",
    "file_type": "EXCEL",
    "data": {
      "sheets": [
        {
          "sheet_name": "2024 Budget",
          "rows": [
            {"Item": "Equipment", "Amount": 5000, "Department": "IT"},
            {"Item": "Supplies", "Amount": 2000, "Department": "Admin"}
          ],
          "row_count": 2,
          "column_count": 3
        }
      ]
    },
    "metadata": {
      "format": "Excel Spreadsheet",
      "sheets_count": 1,
      "total_rows": 2
    }
  }
}
```

---

### 2. Upload Multiple Files

```bash
POST /api/upload/multiple
```

**Request:**
```
Form Data:
- files: (multiple file uploads)
```

**Response:**
```json
{
  "status": "success",
  "message": "Processed 3 files",
  "summary": {
    "total_files": 3,
    "successful": 3,
    "failed": 0,
    "file_types": {
      "EXCEL": 1,
      "PDF": 1,
      "IMAGE": 1
    }
  },
  "files": [
    {
      "file_name": "budget.xlsx",
      "file_type": "EXCEL",
      "data": {...}
    },
    {
      "file_name": "report.pdf",
      "file_type": "PDF",
      "data": {...}
    }
  ]
}
```

---

### 3. Upload & Analyze

```bash
POST /api/upload/analyze?analysis_type=budget
```

**Query Parameters:**
- `analysis_type`: `budget` | `procurement` | `expense` | `cross_channel` | `general`

**Request:**
```
Form Data:
- file: (file upload)
```

**Response:**
```json
{
  "status": "success",
  "message": "File converted and ready for analysis",
  "file_name": "budget.xlsx",
  "file_type": "EXCEL",
  "json_data": {...},
  "metadata": {...},
  "next_step": "Send this JSON to /budget analyzer"
}
```

---

### 4. Get Supported Formats

```bash
GET /api/upload/supported-formats
```

**Response:**
```json
{
  "supported_formats": {
    "PDF": [".pdf"],
    "Word": [".docx", ".doc"],
    "Excel": [".xlsx", ".xls"],
    "Images": [".jpg", ".jpeg", ".png", ".bmp", ".tiff"],
    "CSV": [".csv"]
  },
  "max_file_size_mb": 50,
  "description": "All file types are converted to JSON-structured data for analysis"
}
```

---

### 5. Get Conversion Statistics

```bash
GET /api/upload/conversion-stats
```

**Response:**
```json
{
  "total_files": 10,
  "successful": 9,
  "failed": 1,
  "formats_processed": ["EXCEL", "PDF", "WORD"]
}
```

---

## JSON Output Structure

### Excel File Example

```json
{
  "sheets": [
    {
      "sheet_name": "Budget 2024",
      "columns": ["Item", "Amount", "Department"],
      "rows": [
        {
          "Item": "Equipment",
          "Amount": 5000,
          "Department": "IT"
        },
        {
          "Item": "Supplies",
          "Amount": 2000,
          "Department": "Admin"
        }
      ],
      "row_count": 2,
      "column_count": 3
    }
  ],
  "summary": {
    "Budget 2024": {
      "rows": 2,
      "columns": 3
    }
  }
}
```

### PDF File Example

```json
{
  "total_pages": 3,
  "pages": [
    {
      "page_number": 1,
      "content": "Quarterly Budget Report...",
      "character_count": 2456
    },
    {
      "page_number": 2,
      "content": "Detailed Breakdown...",
      "character_count": 1890
    }
  ],
  "metadata": {
    "Title": "Budget Report",
    "Author": "Finance Team"
  }
}
```

### Image File Example

```json
{
  "filename": "invoice.jpg",
  "dimensions": {
    "width": 1920,
    "height": 1080
  },
  "format": "JPEG",
  "extracted_text": "Invoice #12345\nAmount: $5,000\nDate: 2024-11-16...",
  "character_count": 450
}
```

### Word Document Example

```json
{
  "paragraphs": [
    {
      "paragraph_number": 1,
      "text": "This is the first paragraph",
      "style": "Normal",
      "character_count": 30
    }
  ],
  "tables": [
    {
      "table_number": 1,
      "rows": [
        ["Header 1", "Header 2", "Header 3"],
        ["Data 1", "Data 2", "Data 3"]
      ]
    }
  ]
}
```

---

## Using in Frontend (Streamlit)

### Single File Upload

```python
import requests
import streamlit as st

uploaded_file = st.file_uploader("Upload file")

if uploaded_file:
    files = {"file": (uploaded_file.name, uploaded_file.getbuffer())}
    response = requests.post(
        "http://localhost:8000/api/upload/single",
        files=files
    )
    
    result = response.json()
    json_data = result['file']['data']
    
    # Use json_data for analysis
    st.json(json_data)
```

### Multiple File Upload

```python
uploaded_files = st.file_uploader(
    "Upload files",
    accept_multiple_files=True
)

if uploaded_files:
    files = [
        ("files", (f.name, f.getbuffer()))
        for f in uploaded_files
    ]
    
    response = requests.post(
        "http://localhost:8000/api/upload/multiple",
        files=files
    )
    
    result = response.json()
    
    for file_data in result['files']:
        st.subheader(file_data['file_name'])
        st.json(file_data['data'])
```

---

## Installation

### 1. Install Required Packages

```bash
pip install -r requirements.txt
```

The following packages are used:
- **PyPDF2**: PDF text extraction
- **python-docx**: Word document parsing
- **openpyxl**: Excel file handling
- **Pillow**: Image processing
- **pytesseract**: OCR for images
- **pandas**: Data manipulation

### 2. For Image OCR (Optional but Recommended)

If you want to extract text from images, install Tesseract:

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

**Windows:**
Download from: https://github.com/UB-Mannheim/tesseract/wiki

---

## Usage Examples

### Example 1: Convert Budget Excel & Analyze

```python
from backend.utils.file_converter import FileConverter
from backend.models.budget_model import BudgetAnalyzer

# Convert file
converter = FileConverter()
result = converter.convert_file("budget.xlsx")

# Extract JSON data
budget_json = result['data']

# Pass to BudgetAnalyzer
import pandas as pd
df = pd.DataFrame(budget_json['sheets'][0]['rows'])
analyzer = BudgetAnalyzer(df)
analysis = analyzer.run_all_checks(ppra_rates, geolocator)
```

### Example 2: Extract Text from PDF

```python
converter = FileConverter()
result = converter.convert_file("invoice.pdf")

# Get all text
all_text = ""
for page in result['data']['pages']:
    all_text += page['content']

# Use for analysis or AI model
```

### Example 3: OCR Text from Image

```python
converter = FileConverter()
result = converter.convert_file("receipt.jpg")

# Get extracted text
extracted_text = result['data']['extracted_text']

# Process text
```

---

## Error Handling

### File Not Supported

```python
try:
    result = converter.convert_file("document.xyz")
except ValueError as e:
    print(f"Unsupported format: {e}")
```

### File Conversion Error

```python
result = converter.convert_file("file.pdf")

if result['status'] == 'error':
    print(f"Error: {result['error']}")
```

### Batch Processing with Error Handling

```python
batch_converter = BatchFileConverter()
results = batch_converter.convert_files([
    "file1.pdf",
    "file2.xlsx",
    "file3.jpg"
])

print(f"Successful: {results['summary']['successful']}")
print(f"Failed: {results['summary']['failed']}")
```

---

## Integration with SAFARI AI Models

### Workflow

```
Upload File
    ↓
Convert to JSON
    ↓
Send to Appropriate Analyzer:
├─ Budget JSON → BudgetAnalyzer (with external data integration)
├─ Expense JSON → ExpenseAnalyzer
├─ Procurement JSON → ProcurementAnalyzer
├─ Cross-Channel JSON → CrossChannelEngine
└─ General → LLM/Chatbot
    ↓
Analyze
    ↓
Return Results
```

### Example: Full Workflow

```python
# 1. Upload and convert
result = converter.convert_file("budget.xlsx")
json_data = result['data']

# 2. Parse into dataframe
import pandas as pd
df = pd.DataFrame(json_data['sheets'][0]['rows'])

# 3. Analyze with BudgetAnalyzer
from backend.models.budget_model import BudgetAnalyzer
analyzer = BudgetAnalyzer(df)

# 4. Get results (includes pre-trained + external data)
analysis = analyzer.run_all_checks(ppra_rates, geolocator)

# 5. Return to user
{
    'file_name': 'budget.xlsx',
    'file_type': 'EXCEL',
    'analysis': analysis,
    'methodology': 'Pre-trained logic + Real-time market data'
}
```

---

## Performance Considerations

### File Size Limits

- Default: 50 MB
- Can be adjusted in `upload_router.py`

### Processing Time

| Format | Typical Time |
|--------|--------------|
| Excel | < 1 second |
| PDF (10 pages) | 1-2 seconds |
| Word | < 1 second |
| Image (with OCR) | 2-5 seconds |
| CSV | < 1 second |

### Large File Handling

For files > 10 MB, use `/api/upload/multiple` with batch processing:

```python
# Split large files into chunks
files = split_large_file("huge_budget.xlsx")
results = requests.post(
    "http://localhost:8000/api/upload/multiple",
    files=files
)
```

---

## Limitations & Future Enhancements

### Current Limitations

- Images without clear text may have poor OCR results
- Large PDFs (100+ pages) may take longer
- Scanned PDFs without OCR will extract blank text

### Future Enhancements

- Add support for: PowerPoint, Visio, JSON files
- Implement async processing for large files
- Add caching for frequently uploaded files
- Support for ZIP file extraction
- Optical table detection in images

---

## Testing

### Test Single File Upload

```bash
curl -X POST "http://localhost:8000/api/upload/single" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/file.xlsx"
```

### Test Multiple Files

```bash
curl -X POST "http://localhost:8000/api/upload/multiple" \
  -H "Content-Type: multipart/form-data" \
  -F "files=@/path/to/file1.pdf" \
  -F "files=@/path/to/file2.xlsx"
```

### Test Upload & Analyze

```bash
curl -X POST "http://localhost:8000/api/upload/analyze?analysis_type=budget" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/budget.xlsx"
```

---

## Troubleshooting

### "Import could not be resolved" errors

Run: `pip install -r requirements.txt`

### OCR not working (images)

Install Tesseract separately (see Installation section)

### PDF text extraction returns empty

Some PDFs are image-based. Use OCR with images instead.

### File upload timeout

Split file or increase timeout in `upload_router.py`

---

## Summary

✅ **What You Now Have:**
- Universal file upload system
- Automatic format detection and conversion
- JSON output from ANY file type
- Integration with all SAFARI AI analyzers
- Streamlit UI for easy uploads

🚀 **Next Steps:**
1. Run: `pip install -r requirements.txt`
2. Start backend: `python3 backend/main.py`
3. Start frontend: `streamlit run frontend/app.py`
4. Go to "File Upload" page in sidebar
5. Upload files and start analyzing!
