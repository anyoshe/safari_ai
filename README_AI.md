# 🦁 SAFARI AI - Your AI System Explained

## ⚡ TL;DR - How Your AI Works

```
User Input (Question)
         ↓
    SAFARI BRAIN
    ├─ Understands what user wants
    ├─ Detects intent from keywords
    └─ Routes to right handler
         ├─ General question? → Call LLM ✓
         ├─ Budget question? → Call BudgetAnalyzer ✓
         ├─ Procurement? → Call ProcurementAnalyzer ✓
         ├─ Expense? → Call ExpenseAnalyzer ✓
         └─ Cross-channel? → Call CrossChannelEngine ✓
         ↓
   Model Analyzes Data
   (Pre-trained logic)
         ↓
   Brain Refines Output
   (Makes it human-friendly)
         ↓
   Response to User
```

---

## 📁 Key Files & What They Do

| File | Location | Purpose |
|------|----------|---------|
| **SafariBrainAI** | `backend/brain/agent.py` | Main orchestrator - detects intent, routes to models |
| **BudgetAnalyzer** | `backend/models/budget_model.py` | Pre-trained: checks duplicates, inflation, locations |
| **ProcurementAnalyzer** | `backend/models/procurement_model.py` | Pre-trained: checks overpriced bids, compliance |
| **ExpenseAnalyzer** | `backend/models/expense_model.py` | Pre-trained: checks duplicates, ETIMS, per-diem |
| **CrossChannelEngine** | `backend/models/risk_engine.py` | Pre-trained: correlates budget, procurement, expense |
| **LLMProvider** | `backend/utils/llm_provider.py` | LLM integration - Ollama/OpenAI for general questions |
| **Frontend** | `frontend/app.py` | Streamlit UI - chat interface, file uploads |
| **AI Chatbot Page** | `frontend/pages/5_AI_Chatbot.py` | Direct integration page (recommended) |

---

## 🎯 Intent Detection (Automatic)

Your AI automatically detects what user wants:

| Intent | Keywords | Handler | Action |
|--------|----------|---------|--------|
| **Budget** | budget, cost, inflate, duplicate | `_handle_budget_query()` | Analyzes budget data |
| **Procurement** | tender, bid, vendor, procurement | `_handle_procurement_query()` | Analyzes tender data |
| **Expense** | expense, claim, reimburse, travel | `_handle_expense_query()` | Analyzes expense data |
| **Cross** | cross, correlate, compare, all | `_handle_cross_channel_query()` | Correlates all three |
| **General** | what, why, how, tell, explain | `_handle_general_query()` → LLM | Natural language response |

---

## 🔄 Complete Request Flow

```
┌─────────────────────────────────────────────────────────────┐
│                  1. USER INPUT                              │
│         "Are there duplicate budget items?"                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│     2. FRONTEND (Streamlit) → BRAIN (SafariBrainAI)         │
│        - Receive message                                    │
│        - Get uploaded CSV files                             │
│        - Create/get session                                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│            3. INTENT DETECTION                              │
│  "Are there duplicate budget items?"                        │
│  Keyword: "budget" ✓                                        │
│  Intent: "budget"                                           │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│            4. DATA AVAILABILITY CHECK                       │
│  Is budget_df loaded? YES ✓                                 │
│  Proceed with analysis                                      │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│            5. MODEL SELECTION & EXECUTION                   │
│  Route: _handle_budget_query()                              │
│  Call: BudgetAnalyzer(budget_df)                            │
│  Run: analyzer.run_all_checks()                             │
│  Checks:                                                    │
│    • check_duplicates() → Found: 3                          │
│    • check_inflated_costs() → Found: 2                      │
│    • check_locations() → Found: 0                           │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│            6. RESULT SUMMARIZATION                          │
│  Raw results: {duplicates: 3, inflated: 2, locations: 0}   │
│  Summarized: "3 duplicates found, 2 inflated items"        │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│     7. OPTIONAL LLM ENHANCEMENT (if available)              │
│  Ollama/OpenAI adds natural language:                       │
│  "Found 3 projects listed twice:                            │
│   • Road X: $100k each                                      │
│   • Bridge Y: $250k each                                    │
│   • Hospital Z: $500k each                                  │
│                                                             │
│   Additionally, 2 items exceed PPRA rates:                  │
│   • Stationery: 5x PPRA rate                                │
│   • Equipment: 3x PPRA rate"                                │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│            8. RESPONSE TO FRONTEND                          │
│  {                                                          │
│    session_id: "session_123",                               │
│    intent: "budget",                                        │
│    response: {                                              │
│      summary: "3 duplicates found, 2 inflated items",       │
│      raw: {...detailed results...}                          │
│    },                                                       │
│    conversation_length: 1                                   │
│  }                                                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│            9. FRONTEND DISPLAYS                             │
│  ✓ Chat bubble with response                                │
│  ✓ Intent badge: "🟦 Budget"                                │
│  ✓ Expandable detailed analysis                             │
│  ✓ Added to chat history                                    │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│            10. USER SEES ANSWER                             │
│  "3 duplicates found, 2 inflated items                      │
│   • Road X listed 2x: $100,000 each                         │
│   • Bridge Y listed 2x: $250,000 each                       │
│   • Hospital Z listed 2x: $500,000 each                     │
│   • Stationery: $5,000 vs PPRA $1,000 (5x)                 │
│   • Equipment: $25,000 vs PPRA $8,000 (3x)                 │
│                                                             │
│   Action Items:                                             │
│   1. Consolidate duplicate projects                         │
│   2. Review stationery budget allocation                    │
│   3. Verify equipment pricing"                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🧠 The Five Question Types

### Type 1: BUDGET
```
User: "Check my budget for issues"
↓ Brain detects: "budget"
↓ Routes to: BudgetAnalyzer
↓ Model checks:
  ✓ Duplicate projects
  ✓ Inflated costs (vs PPRA benchmark)
  ✓ Invalid locations
↓ Response: Summary of issues
```

### Type 2: PROCUREMENT
```
User: "Review procurement compliance"
↓ Brain detects: "procurement"
↓ Routes to: ProcurementAnalyzer
↓ Model checks:
  ✓ Overpriced bids
  ✓ Vendor compliance
  ✓ Missing documents
↓ Response: Summary of issues
```

### Type 3: EXPENSE
```
User: "Audit expense claims"
↓ Brain detects: "expense"
↓ Routes to: ExpenseAnalyzer
↓ Model checks:
  ✓ Duplicate claims
  ✓ ETIMS violations
  ✓ Per-diem violations
↓ Response: Summary of issues
```

### Type 4: CROSS-CHANNEL
```
User: "Correlate all my data"
↓ Brain detects: "cross"
↓ Routes to: CrossChannelEngine
↓ Model correlates:
  ✓ Budget vs Procurement
  ✓ Procurement vs Expense
  ✓ Budget vs Expense
↓ Response: System-wide findings
```

### Type 5: GENERAL (LLM)
```
User: "What is financial compliance?"
↓ Brain detects: NO domain keyword
↓ Routes to: LLM (Ollama/OpenAI/Fallback)
↓ LLM generates:
  ✓ Natural language response
  ✓ Educational content
  ✓ SAFARI AI capabilities overview
↓ Response: Informative answer
```

---

## 🚀 Quick Start

### 1. Access the AI
```
Open: http://localhost:8501
Page: Main app or 5_AI_Chatbot (recommended)
```

### 2. Upload Data (Optional)
```
Sidebar: Upload Budget CSV
         Upload Tender CSV
         Upload Expense CSV
```

### 3. Ask Questions
```
"Check for duplicate budget items"        → Budget analysis
"Find overpriced tenders"                 → Procurement analysis
"Audit my expenses"                        → Expense analysis
"Cross-check all data"                     → Cross-channel analysis
"What is budgeting?"                       → LLM response
"How do I prevent fraud?"                  → LLM response
```

### 4. View Results
```
✓ Main response in chat
✓ Intent badge shows domain
✓ Click "Detailed Analysis" for raw data
✓ Expandable findings
```

---

## 🔌 System Architecture

```
┌─────────────────────────────────────────────────────┐
│          FRONTEND (Streamlit)                       │
│        http://localhost:8501                        │
│  - Chat interface                                   │
│  - File uploaders                                   │
│  - Session management                               │
└─────────────────┬───────────────────────────────────┘
                  │ HTTP Request
                  ▼
┌─────────────────────────────────────────────────────┐
│          BACKEND (FastAPI)                          │
│        http://localhost:8000                        │
│  - API endpoints                                    │
│  - Request routing                                  │
│  - Session persistence                              │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│          BRAIN (SafariBrainAI)                      │
│        backend/brain/agent.py                       │
│  - Intent detection                                 │
│  - Model routing                                    │
│  - Context management                               │
└─────────────────┬───────────────────────────────────┘
                  │
        ┌─────────┼─────────┬──────────┐
        │         │         │          │
        ▼         ▼         ▼          ▼
    ┌────┐   ┌────────┐ ┌─────┐  ┌───────┐
    │Bud │   │Procure │ │Expn │  │Cross  │
    │get │   │ment    │ │ se  │  │ Chnnl │
    └────┘   └────────┘ └─────┘  └───────┘
        │         │         │          │
        └─────────┼─────────┴──────────┘
                  │
                  ▼
    ┌─────────────────────────────────┐
    │     LLM (Ollama/OpenAI)          │
    │  For general knowledge questions │
    └─────────────────────────────────┘
```

---

## 📊 What Each Model Does

### BudgetAnalyzer
```python
Checks:
  • Duplicates: Same project listed multiple times
  • Inflated: Budget > PPRA benchmark
  • Locations: Invalid or missing location data
  
Returns:
  {
    "duplicates": [...5 rows...],
    "inflated": [...2 rows...],
    "location_issues": [...]
  }
```

### ProcurementAnalyzer
```python
Checks:
  • Overpriced: Bid > fair market value
  • Compliance: Vendor tax/doc status
  • Missing: Required documents
  • Geolocation: Location consistency
  
Returns:
  {
    "overpriced": [...],
    "non_compliant": [...],
    "missing_docs": [...],
    "geolocation_issues": [...]
  }
```

### ExpenseAnalyzer
```python
Checks:
  • Duplicates: Same expense claimed twice
  • ETIMS: Invalid invoice numbers
  • Per-diem: Exceeds daily limits
  • Staff anomalies: Suspicious patterns
  
Returns:
  {
    "duplicate_claims": [...],
    "etims_invalid": [...],
    "over_claims": [...],
    "staff_anomalies": [...]
  }
```

### CrossChannelEngine
```python
Correlates:
  • Budget ↔ Procurement: Do tenders match budget?
  • Procurement ↔ Expense: Are expenses justified?
  • Budget ↔ Expense: Overall spending compliance?
  
Returns:
  {
    "budget_tender_mismatches": [...],
    "suspicious_patterns": [...],
    "risk_score": 0.65
  }
```

---

## 💡 Understanding Your AI

### ✅ What It Does Automatically

- **Detects Intent** - Understands what user is asking
- **Routes Queries** - Sends to right model
- **Analyzes Data** - Pre-trained logic examines uploaded CSVs
- **Refines Results** - Makes technical output human-readable
- **Enhances with LLM** - Optional natural language polish
- **Maintains Context** - Remembers conversation history
- **Handles Errors** - Graceful fallbacks if data missing

### ✅ What You Control

- **Upload Data** - Provide CSV files
- **Ask Questions** - Type natural questions
- **Choose LLM** - Ollama (free) or OpenAI (paid) or none (fallback)
- **Review Results** - Expand to see details

### ✅ What's Pre-Configured

- **Intent Keywords** - Already set up
- **Model Logic** - Already programmed
- **Routing Rules** - Already implemented
- **Session Management** - Already handled
- **Error Handling** - Already in place

---

## 🎓 Documentation Available

| Document | Purpose |
|----------|---------|
| **HOW_AI_WORKS.md** | High-level overview (this file) |
| **AI_WORKFLOW.md** | Complete execution flow with diagrams |
| **INTENT_GUIDE.md** | Intent detection & routing details |
| **COMPLETE_EXECUTION_FLOW.md** | Step-by-step user journey |
| **ARCHITECTURE.md** | System components & design |
| **FLOW_DIAGRAM.md** | Visual request flow |
| **CODE_WALKTHROUGH.md** | Code-level execution trace |

---

## 🔧 Configuration

### .env File
```
LLM_PROVIDER=ollama                    # Which LLM to use
OLLAMA_API_URL=http://localhost:11434  # Ollama server URL
OPENAI_API_KEY=sk-...                  # Optional OpenAI key
```

### Streamlit Config
```toml
[server]
port = 8501
runOnSave = false

[client]
showErrorDetails = true
```

---

## ✨ Key Features

✅ **Intelligent Intent Detection**
  - Automatic keyword recognition
  - Contextual resolution
  - Multi-turn understanding

✅ **Pre-Trained Domain Models**
  - Budget analysis logic built-in
  - Procurement rules pre-programmed
  - Expense validation logic ready
  - Cross-channel correlation logic ready

✅ **Smart Routing**
  - General questions → LLM
  - Domain questions → Specific model
  - No configuration needed

✅ **LLM Integration**
  - Try Ollama first (local, free)
  - Fall back to OpenAI (cloud, paid)
  - Always have fallback rules

✅ **Session Management**
  - Persistent conversation history
  - Context across turns
  - Multi-user support

✅ **Data Privacy**
  - Ollama runs locally
  - No cloud upload (unless using OpenAI)
  - Session data stays on machine

---

## 🚨 Troubleshooting

**Q: I uploaded files but AI isn't analyzing?**
A: Check that your CSV has the right columns (project_name, amount, item, etc)

**Q: General questions not answering well?**
A: Install Ollama or set OPENAI_API_KEY for better responses

**Q: Intent detected wrong?**
A: Use clearer keywords or upload relevant CSV file

**Q: Multi-turn questions not understood?**
A: AI uses conversation history - it works automatically

---

## 🎯 Next Steps

1. **Upload Test Data**
   - Try with small CSV first
   - See how models respond

2. **Ask Domain Questions**
   - "Check for budget issues"
   - "Find overpriced bids"
   - "Audit expenses"

3. **Try General Questions**
   - Install Ollama or set OpenAI key
   - "What is financial compliance?"

4. **Explore Multi-Turn**
   - Ask follow-up questions
   - See context in action

5. **Review Detailed Results**
   - Click "Detailed Analysis"
   - See raw findings
   - Understand the data

---

## 📞 Support

Your AI is fully functional and documented:
- ✅ Brain configured correctly
- ✅ Models loaded with logic
- ✅ LLM integration ready
- ✅ Frontend operational
- ✅ Backend running

**Just start using it!** 🦁
