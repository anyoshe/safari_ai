# SAFARI AI System Architecture Summary

## The Brain of Your Application

### Entry Point
**The entry point of your brain AI is the `/ai/chat` endpoint** in:
- **File:** `backend/routers/ai_router.py` (line ~80)
- **Class:** `SafariBrainAI` in `backend/brain/agent.py` (line ~130)
- **Method:** `chat(session_id, user_message, **data_context)`

---

## How It Works (3-Step Overview)

```
┌─────────────┐
│   Request   │  User asks: "What is budgeting?"
└──────┬──────┘
       │
       ▼
┌──────────────────────────────────────────┐
│  /ai/chat endpoint (ai_router.py)        │
│  • Receives HTTP POST request            │
│  • Parses message and data               │
│  • Calls: brain.chat(...)                │
└──────────────────┬───────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────┐
│  SafariBrainAI.chat() (agent.py)         │
│  • Detects intent: "budget" or "general" │
│  • Routes to handler                     │
│  • Maintains conversation history        │
│  • Returns response                      │
└──────────────────┬───────────────────────┘
                   │
       ┌───────────┼───────────┐
       │           │           │
       ▼           ▼           ▼
    Budget    Procurement   General
    Handler     Handler    Handler (LLM)
       │           │           │
       └───────────┼───────────┘
                   │
                   ▼
         ┌──────────────────┐
         │  Domain Model    │
         │  or              │
         │  LLM Response    │
         └──────────────────┘
                   │
                   ▼
         ┌──────────────────┐
         │  Return Response │
         │  to User         │
         └──────────────────┘
```

---

## Components Breakdown

### 1. API Router (Entry Point)
**File:** `backend/routers/ai_router.py`

```python
@router.post("/chat")
async def chat_with_ai(req: ChatRequest):
    # This receives every chat message from Streamlit
    result = brain.chat(
        session_id=req.session_id,
        user_message=req.message,
        budget_df=...,
        tender_df=...,
        expense_df=...,
        ppra_rates=...
    )
```

### 2. SafariBrainAI (The Orchestrator)
**File:** `backend/brain/agent.py`

**Key Methods:**
- `chat()` - Main entry point
- `understand_intent()` - Detects what type of query it is
- `_handle_budget_query()` - Handles budget queries
- `_handle_procurement_query()` - Handles procurement queries
- `_handle_expense_query()` - Handles expense queries
- `_handle_cross_channel_query()` - Handles cross-channel queries
- `_handle_general_query()` - Handles general questions (LLM)

**Flow:**
1. Receives message
2. Detects intent (5 types: budget, procurement, expense, cross, general)
3. Routes to appropriate handler
4. Handler either:
   - Calls domain model (for budget/procurement/expense/cross)
   - Calls LLM (for general questions)
5. Returns response

### 3. Domain Models (Analyzers)
**Files:** `backend/models/`

| Model | File | Purpose |
|-------|------|---------|
| **BudgetAnalyzer** | `budget_model.py` | Detects inflated costs, duplicates, location issues |
| **ProcurementAnalyzer** | `procurement_model.py` | Detects overpriced bids, vendor issues |
| **ExpenseAnalyzer** | `expense_model.py` | Detects duplicate claims, ETIMS violations |
| **CrossChannelEngine** | `risk_engine.py` | Correlates budget, procurement, expense |

### 4. LLM Provider (For General Questions)
**File:** `backend/utils/llm_provider.py`

Supports two LLM providers:
- **Ollama** (Free, local, private) ← Recommended
- **OpenAI** (Paid, cloud)

When user asks general questions like "What is budgeting?", the system:
1. Detects intent as "general"
2. Calls `_handle_general_query()`
3. Uses LLM to generate natural language response

### 5. Conversation Context
**File:** `backend/brain/agent.py` (ConversationContext class)

Maintains:
- `history` - All messages in conversation
- `data_context` - Uploaded files (budget, tender, expense CSVs)
- `last_intent` - Previous intent (for contextual follow-ups)
- `analysis_results` - Cached results from previous queries

---

## Intent Detection Logic

```python
def understand_intent(self, text: str) -> str:
    text_lower = text.lower()
    
    # Check keywords in order of priority
    if any(word in text_lower for word in ["budget", "budgeting"]):
        return "budget"
    
    if any(word in text_lower for word in ["tender", "procurement", "bid"]):
        return "procurement"
    
    if any(word in text_lower for word in ["expense", "claim", "reimburs"]):
        return "expense"
    
    if any(word in text_lower for word in ["cross", "correlate", "compare"]):
        return "cross"
    
    # Default: treat as general question
    return "general"
```

**Examples:**
- "Analyze the budget" → `budget`
- "Check procurement bids" → `procurement`
- "Find expense claims" → `expense`
- "Correlate all data" → `cross`
- "What is PPRA?" → `general`

---

## When Data is Missing

If user asks about data type but hasn't uploaded data:

```
User: "Analyze my budget"
SafariBrainAI.understand_intent() → "budget"
_handle_budget_query():
  if budget_df is None or empty:
    return "Please upload a budget CSV file"
```

---

## When Using LLM

For "general" intent questions:

```
User: "What is budgeting?"
SafariBrainAI.understand_intent() → "general"
_handle_general_query():
  llm = get_llm()  # Gets Ollama or OpenAI
  response = llm.generate_response(
    user_message="What is budgeting?",
    conversation_history=[...],
    system_prompt="You are SAFARI AI..."
  )
  return response
```

---

## Request/Response Flow

### Request Format
```json
{
    "session_id": "user_123",
    "message": "What is budgeting?",
    "budget": [{"item": "Project A", "cost": 100000}],
    "tenders": [],
    "expenses": []
}
```

### Response Format
```json
{
    "session_id": "user_123",
    "intent": "general",
    "summary": "Budgeting is the process of...",
    "raw": {},
    "conversation_length": 2
}
```

---

## How to Extend It

### Add New Query Type

1. **Update intent detection:**
   ```python
   def understand_intent(self, text):
       if "risk" in text.lower():
           return "risk"
   ```

2. **Add handler:**
   ```python
   def _handle_risk_query(self, user_message, context):
       return self.run_risk_analysis(...)
   ```

3. **Add to chat() routing:**
   ```python
   if intent == "risk":
       response = self._handle_risk_query(user_message, context)
   ```

4. **Create model if needed:**
   ```python
   # backend/models/risk_model.py
   class RiskAnalyzer:
       def run_all_checks(self):
           pass
   ```

---

## Key Files to Know

```
backend/
├── main.py                              ◄─ FastAPI app
├── routers/
│   └── ai_router.py                     ◄─ ENTRY POINT: /ai/chat endpoint
├── brain/
│   └── agent.py                         ◄─ ORCHESTRATOR: SafariBrainAI class
├── models/
│   ├── budget_model.py                  ◄─ Budget analysis
│   ├── procurement_model.py             ◄─ Procurement analysis
│   ├── expense_model.py                 ◄─ Expense analysis
│   └── risk_engine.py                   ◄─ Cross-channel analysis
└── utils/
    └── llm_provider.py                  ◄─ Ollama/OpenAI integration
```

---

## Summary Table

| Question | Answer |
|----------|--------|
| **Where is the entry point?** | `/ai/chat` endpoint in `ai_router.py` |
| **What is the orchestrator?** | `SafariBrainAI` class in `agent.py` |
| **How does it decide what to do?** | `understand_intent()` detects intent, then routes |
| **Where are domain models?** | `backend/models/` directory |
| **Where is LLM support?** | `backend/utils/llm_provider.py` |
| **How is conversation maintained?** | `ConversationContext` stores session state |
| **What LLMs are supported?** | Ollama (local, free) and OpenAI (cloud, paid) |
| **How can I add new functionality?** | Add intent → Add handler → Add model |

---

## Diagram: Complete System

```
┌─────────────────────────────────────────────────────────────────┐
│                    STREAMLIT FRONTEND                           │
│              (frontend/pages/0_Ask_SAFARI_AI.py)               │
│                     http://localhost:8501                       │
└────────────────────────────┬──────────────────────────────────┘
                             │ HTTP POST
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FASTAPI BACKEND                              │
│              (backend/main.py - FastAPI app)                   │
└────────────────────────────┬──────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  AI ROUTER (backend/routers/ai_router.py)                       │
│  ├─ POST /ai/chat  ◄─ ENTRY POINT                             │
│  ├─ GET /conversation/{id}                                     │
│  └─ POST /ask                                                   │
└────────────────────────────┬──────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  SAFARI BRAIN AI (backend/brain/agent.py)                       │
│  ├─ chat() method  ◄─ ORCHESTRATOR                             │
│  ├─ understand_intent()                                        │
│  └─ Routers to handlers:                                       │
│     ├─ _handle_budget_query()                                 │
│     ├─ _handle_procurement_query()                            │
│     ├─ _handle_expense_query()                                │
│     ├─ _handle_cross_channel_query()                          │
│     └─ _handle_general_query()  ◄─ LLM HERE                  │
└────────────────────────────┬──────────────────────────────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
              ▼              ▼              ▼
      ┌────────────┐ ┌────────────┐ ┌────────────┐
      │  BUDGET    │ │PROCUREMENT │ │  EXPENSE   │
      │  MODEL     │ │  MODEL     │ │  MODEL     │
      │(budget_    │ │(procurement│ │(expense_   │
      │model.py)   │ │_model.py)  │ │model.py)   │
      └────────────┘ └────────────┘ └────────────┘
              │              │              │
              └──────────────┼──────────────┘
                             │
         ┌───────────────────┴───────────────────┐
         │                                       │
         ▼                                       ▼
  ┌──────────────┐                     ┌──────────────────┐
  │CROSS-CHANNEL │                     │  LLM PROVIDER    │
  │  ENGINE      │                     │  (llm_provider.py)
  │(risk_engine  │                     │  ├─ Ollama       │
  │.py)          │                     │  └─ OpenAI       │
  └──────────────┘                     └──────────────────┘
```

