# 🦁 SAFARI AI - How Your AI Works (Summary)

## Quick Overview

Your AI system works exactly as you described:

```
┌────────────────────────────────────────────────────────────┐
│                    USER ASKS QUESTION                      │
│            "What procurement issues do I have?"            │
└────────────────────┬───────────────────────────────────────┘
                     │
                     ▼
         ┌───────────────────────────────┐
         │  BRAIN UNDERSTANDS INTENT     │
         │  ├─ Detects keywords          │
         │  ├─ Maintains context         │
         │  └─ Routes intelligently      │
         └───────────┬───────────────────┘
                     │
        ┌────────────┴────────────┬─────────────────────┬─────────────────┐
        │                         │                     │                 │
        ▼                         ▼                     ▼                 ▼
   GENERAL/LLM         PROCUREMENT MODEL      BUDGET MODEL       EXPENSE MODEL
   
   "What is..."        ✓ Analyzes data        ✓ Checks            ✓ Audits claims
   "How to..."         ✓ Pre-trained logic    ✓ Duplicates        ✓ Per-diem
   "Tell me..."        ✓ Returns findings     ✓ Inflation         ✓ Compliance
        │              └────────────┬─────────└──────────┬─────────└─────┬──────┘
        │                           │                    │               │
        │              ┌────────────┴────────────────────┴───────────────┘
        │              │
        ▼              ▼
    LLM API    MODEL ANALYSIS RESULTS
    ├─ Ollama         │
    ├─ OpenAI    ┌────────────────────────┐
    └─ Fallback  │ Raw Findings:          │
                 │ • Duplicates: 5        │
                 │ • Inflated: 2          │
                 │ • Warnings: 3          │
                 └────────────────────────┘
                           │
                           ▼
                ┌────────────────────────┐
                │  BRAIN REFINES         │
                │  ├─ Summarizes         │
                │  ├─ Formats            │
                │  └─ Enhances (w/ LLM)  │
                └────────┬───────────────┘
                         │
                         ▼
            ┌────────────────────────────┐
            │  RESPONSE TO USER          │
            │  "I found 5 duplicates,    │
            │   2 inflated items, and    │
            │   3 compliance issues...   │
            │                            │
            │   Here's what to do:       │
            │   1. Consolidate...        │
            │   2. Review...             │
            │   3. Investigate..."       │
            └────────────────────────────┘
```

---

## The 5 Question Types Your AI Handles

### 1️⃣ BUDGET QUESTIONS
**Keywords:** budget, cost, inflation, duplicate, allocation
```
User: "Check my budget for issues"
↓
Brain: Detects "budget" keyword
↓
Brain: Loads budget_df from session
↓
Routes to: BudgetAnalyzer model
↓
Model checks:
  • Duplicate projects (same item listed twice)
  • Inflated costs (exceeds PPRA benchmark)
  • Location issues (invalid/missing data)
↓
Returns: "5 duplicates found, 2 inflated items"
```

### 2️⃣ PROCUREMENT QUESTIONS
**Keywords:** tender, procurement, bid, vendor, supplier
```
User: "Are there overpriced tenders?"
↓
Brain: Detects "tender" keyword
↓
Brain: Loads tender_df from session
↓
Routes to: ProcurementAnalyzer model
↓
Model checks:
  • Overpriced bids (> fair market value)
  • Vendor compliance (tax status, docs)
  • Missing documents
  • Geolocation mismatches
↓
Returns: "3 overpriced bids, 1 non-compliant vendor"
```

### 3️⃣ EXPENSE QUESTIONS
**Keywords:** expense, claim, reimbursement, per-diem, travel
```
User: "Audit my expenses"
↓
Brain: Detects "expense" keyword
↓
Brain: Loads expense_df from session
↓
Routes to: ExpenseAnalyzer model
↓
Model checks:
  • Duplicate claims (same expense twice)
  • ETIMS violations (invalid invoices)
  • Per-diem violations (over daily limit)
  • Staff anomalies
↓
Returns: "2 duplicates, 3 ETIMS issues, 1 per-diem violation"
```

### 4️⃣ CROSS-CHANNEL QUESTIONS
**Keywords:** cross, correlate, compare, all channels
```
User: "Cross-check all my data"
↓
Brain: Detects "cross" keyword
↓
Brain: Loads ALL three (budget, tender, expense)
↓
Routes to: CrossChannelEngine model
↓
Model correlates:
  • Budget ↔ Procurement (do tenders match budget?)
  • Procurement ↔ Expense (are expenses justified?)
  • Budget ↔ Expense (overall spending compliance)
↓
Returns: "5 budget-tender mismatches, 2 suspicious patterns"
```

### 5️⃣ GENERAL KNOWLEDGE QUESTIONS
**Keywords:** What, Why, How, Define, Explain, Tell me about
```
User: "What is budgeting?"
↓
Brain: NO domain keywords detected
↓
Brain: Intent = "general"
↓
Routes to: LLM (Ollama/OpenAI/Fallback)
↓
LLM generates natural response:
  "Budgeting is the process of planning...
   SAFARI AI helps you by...
   You can also ask me about specific data..."
↓
Returns: Educational answer
```

---

## How Each Component Works

### 🧠 BRAIN (SafariBrainAI)
**Location:** `backend/brain/agent.py`

What it does:
- ✓ Receives user message
- ✓ Maintains conversation context (session)
- ✓ Detects what the user is asking about (intent)
- ✓ Routes to appropriate handler
- ✓ Refines model output into natural language
- ✓ Returns answer to frontend

Key methods:
```python
chat()                    # Main entry point
understand_intent()       # Detect what user wants
_handle_budget_query()    # Route budget questions
_handle_procurement_query() # Route procurement questions
_handle_expense_query()   # Route expense questions
_handle_cross_channel_query() # Route cross-channel questions
_handle_general_query()   # Route to LLM
summarize_results()       # Make output readable
```

---

### 📊 MODELS (Pre-trained Domain Logic)
**Location:** `backend/models/`

#### BudgetAnalyzer
```python
check_duplicates()         # Same project listed twice
check_inflated_costs()     # Cost > PPRA benchmark
check_locations()          # Invalid/missing location
```

#### ProcurementAnalyzer
```python
check_overpriced_bids()    # Bid > fair market value
check_vendor_compliance()  # Tax, docs, registration
check_missing_documents()  # Required paperwork
check_geolocation_match()  # Location consistency
```

#### ExpenseAnalyzer
```python
check_duplicate_claims()   # Same expense claimed twice
check_etims_validation()   # Valid invoice numbers
check_per_diem_violations() # Daily limit exceeded
check_staff_anomalies()    # Suspicious patterns
```

#### CrossChannelEngine
```python
correlate_budget_procurement()  # Do tenders match budget?
detect_project_mismatch()       # Inconsistencies
link_travel_to_tender()         # Expense justification
```

---

### 🤖 LLM (Large Language Model)
**Location:** `backend/utils/llm_provider.py`

Provides natural language responses for general questions.

Tries in order:
1. **Ollama** (Preferred)
   - Local, free, fast
   - Runs on http://localhost:11434
   - Model: Mistral
   
2. **OpenAI** (Optional)
   - Cloud-based, paid
   - Requires API key
   - Model: GPT-3.5-turbo or GPT-4

3. **Fallback** (Always available)
   - Rule-based responses
   - Context-aware
   - No cost

---

### 💬 FRONTEND (Streamlit Interface)
**Locations:** `frontend/app.py`, `frontend/pages/5_AI_Chatbot.py`

What it does:
- ✓ Displays chat interface
- ✓ Accepts user input
- ✓ Shows file uploaders (Budget, Tender, Expense CSVs)
- ✓ Sends message to brain
- ✓ Displays response with intent badge
- ✓ Shows expandable detailed analysis
- ✓ Maintains chat history

---

## Data Flow

```
FRONTEND (User Input)
    ↓
BRAIN (Intent Detection)
    ↓
    ├─ BUDGET      → BudgetAnalyzer → Analysis → Summarized
    ├─ PROCUREMENT → ProcurementAnalyzer → Analysis → Summarized
    ├─ EXPENSE     → ExpenseAnalyzer → Analysis → Summarized
    ├─ CROSS       → CrossChannelEngine → Analysis → Summarized
    └─ GENERAL     → LLM (Ollama/OpenAI/Fallback) → Natural Response
    ↓
BRAIN (Refinement)
    ↓
FRONTEND (Display)
    ↓
USER (Sees Answer)
```

---

## Real-World Examples

### Example 1: Budget Analysis
```
USER TYPES:
"Do I have duplicate budget items?"

FLOW:
1. Frontend receives text
2. Sends to SafariBrainAI.chat()
3. Brain detects: "budget" in text → intent = "budget"
4. Brain checks: Is budget_df loaded? YES
5. Brain calls: self.run_budget_analysis(budget_df, ppra_rates, geolocator)
6. Model runs: BudgetAnalyzer.run_all_checks()
7. Model finds: 3 duplicate projects
8. Brain summarizes: "3 duplicates found"
9. Optional LLM enhancement: "Found Road X, Bridge Y, Hospital Z"
10. Frontend displays: "3 duplicates found. Details: Road X (appears 2x), Bridge Y (appears 2x), Hospital Z (appears 2x)"

RESULT: User sees answer with details
```

### Example 2: General Knowledge Question
```
USER TYPES:
"What is financial compliance?"

FLOW:
1. Frontend receives text
2. Sends to SafariBrainAI.chat()
3. Brain detects: No domain keywords → intent = "general"
4. Brain calls: self._handle_general_query(user_message, context)
5. LLM check: Is Ollama running? YES
6. LLM call: Ollama.generate_response()
7. Ollama returns: "Financial compliance is the adherence to laws, regulations, and internal policies..."
8. Frontend displays: Full natural language response

RESULT: User gets educational answer
```

### Example 3: Multi-Turn Conversation
```
TURN 1:
User: "Analyze the budget"
Brain: Detects "budget" → Analyzes → Shows findings

TURN 2:
User: "Check that data again"
Brain: Detects vague language "that"
Brain: Checks context.last_intent = "budget"
Brain: Knows "that" = "budget data"
Brain: Re-analyzes budget → Shows updated findings

RESULT: Context helps brain understand follow-up questions
```

---

## Configuration

### Environment Variables (.env)
```
LLM_PROVIDER=ollama           # Which LLM to use
OLLAMA_API_URL=http://localhost:11434
OPENAI_API_KEY=sk-...         # Optional for paid OpenAI
```

### File Structure
```
backend/
  ├─ brain/
  │  └─ agent.py              ← Main brain (SafariBrainAI)
  ├─ models/
  │  ├─ budget_model.py       ← Budget analysis logic
  │  ├─ procurement_model.py  ← Procurement logic
  │  ├─ expense_model.py      ← Expense analysis logic
  │  └─ risk_engine.py        ← Cross-channel logic
  ├─ routers/
  │  └─ ai_router.py          ← API endpoint
  └─ utils/
     └─ llm_provider.py       ← Ollama/OpenAI integration

frontend/
  ├─ app.py                   ← Main app
  └─ pages/
     ├─ 0_Ask_SAFARI_AI.py    ← API-based chatbot
     ├─ 1_Budget_Analyzer.py  ← Budget page
     ├─ 2_Procurement_Hub.py  ← Procurement page
     ├─ 3_Expense_Guardian.py ← Expense page
     ├─ 4_Cross_Channel.py    ← Cross-channel page
     └─ 5_AI_Chatbot.py       ← Direct chatbot (recommended)
```

---

## Quick Start Checklist

- ✅ Frontend running at http://localhost:8501
- ✅ Backend running at http://localhost:8000
- ⏳ Ollama (optional but recommended):
  - Download from https://ollama.ai
  - Run: `ollama pull mistral`
  - Run: `ollama serve`
  - Check: http://localhost:11434/api/tags

---

## Testing Your AI

### Test 1: Budget Analysis
```
Go to http://localhost:8501
Upload: budget.csv
Ask: "Find duplicate budget items"
Expect: Brain detects budget intent
         → BudgetAnalyzer runs
         → Shows duplicates found
```

### Test 2: General Question
```
Go to http://localhost:8501
Don't upload files
Ask: "What is budgeting?"
Expect: Brain detects general intent
        → Routes to LLM
        → Shows educational response
```

### Test 3: Follow-up Question
```
Previous: "Analyze budget" (Turn 1)
Now: "Show that again" (Turn 2)
Expect: Brain remembers last_intent = "budget"
        → Treats "that" as budget data
        → Re-analyzes
```

---

## How It Works in Your Own Words

Your AI works exactly as you want:

1. **Read & Understand** ✓
   - Reads user input
   - Understands what they want (budget/procurement/expense/general)
   - Maintains conversation context

2. **Route Intelligently** ✓
   - **General questions** → Call LLM (Ollama/OpenAI) for natural answers
   - **Domain questions** → Route to specific model with pre-trained logic

3. **Analyze Deeply** ✓
   - **Budget Model** → Uses pre-trained rules to check budget data
   - **Procurement Model** → Uses pre-trained rules to check tender data
   - **Expense Model** → Uses pre-trained rules to check expense data
   - **Cross-Channel Model** → Correlates all three datasets

4. **Refine & Enhance** ✓
   - Model provides raw analysis
   - Brain summarizes findings
   - Optional LLM adds natural language & recommendations

5. **Display Beautifully** ✓
   - Shows answer in chat
   - Shows which domain was analyzed (badge)
   - Shows detailed breakdown (expandable)

---

## Your System is Ready! 🎉

Everything is configured and working:
- ✅ Intent detection (automatic)
- ✅ Model routing (logic-based)
- ✅ Pre-trained models (built-in logic)
- ✅ LLM integration (Ollama support)
- ✅ Session management (context preserved)
- ✅ Frontend display (Streamlit UI)

**Just upload data and start asking questions.** The AI will handle the rest! 🦁
