# SAFARI AI Architecture & Entry Point Flow

## Entry Point: Where Requests Start

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           FRONTEND (Streamlit)                          │
│                   http://localhost:8501                                 │
│                                                                         │
│  User types: "What is budgeting?"                                      │
└────────────────────────────────┬──────────────────────────────────────┘
                                 │ HTTP POST
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                  BACKEND API (FastAPI)                                  │
│                   http://localhost:8000                                 │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  backend/main.py  (Entry Point)                                 │  │
│  │  ├─ Creates FastAPI app                                         │  │
│  │  ├─ Includes all routers                                        │  │
│  │  └─ Serves at port 8000                                         │  │
│  └────────────────────────────┬─────────────────────────────────────┘  │
│                               │                                         │
│  ┌────────────────────────────▼─────────────────────────────────────┐  │
│  │  backend/routers/ai_router.py  (Main Orchestrator Router)       │  │
│  │  ├─ POST /ai/chat ◄────────────┐ (YOUR ENTRY POINT!)           │  │
│  │  ├─ GET /conversation/{id}      │                              │  │
│  │  └─ POST /ask (legacy)          │                              │  │
│  └────────────────────────────┬────────────────────────────────────┘  │
│                               │ Calls                                  │
│  ┌────────────────────────────▼──────────────────────────────────────┐ │
│  │  backend/brain/agent.py  (SAFARI BRAIN AI - The Orchestrator)    │ │
│  │                                                                    │ │
│  │  SafariBrainAI CLASS:                                            │ │
│  │  ├─ chat() method (receives user message)                        │ │
│  │  ├─ understand_intent() (analyzes query intent)                  │ │
│  │  ├─ Routes to specific handlers:                                 │ │
│  │  │  ├─ _handle_budget_query()                                    │ │
│  │  │  ├─ _handle_procurement_query()                              │ │
│  │  │  ├─ _handle_expense_query()                                   │ │
│  │  │  ├─ _handle_cross_channel_query()                             │ │
│  │  │  └─ _handle_general_query()  ◄─ LLM INTEGRATION HERE         │ │
│  │  └─ Maintains ConversationContext (session state)               │ │
│  └────────────────────────────┬──────────────────────────────────────┘ │
│                               │ Routes based on intent                  │
└───────────────────────────────┼──────────────────────────────────────────┘
                 ┌──────────────┼──────────────────┬─────────────────┐
                 │              │                  │                 │
                 ▼              ▼                  ▼                 ▼
        ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
        │   BUDGET     │ │ PROCUREMENT  │ │   EXPENSE    │ │ CROSS-CH     │
        │   ANALYZER   │ │   ANALYZER   │ │   ANALYZER   │ │ ANALYSIS     │
        ├──────────────┤ ├──────────────┤ ├──────────────┤ ├──────────────┤
        │ Detects:     │ │ Detects:     │ │ Detects:     │ │ Correlates:  │
        │ • Inflation  │ │ • Overpriced │ │ • Duplicates │ │ • Budget vs  │
        │ • Duplicates │ │   bids       │ │ • ETIMS fail │ │   procurement│
        │ • Bad geo    │ │ • Vendor     │ │ • Per-diem   │ │ • Tender vs  │
        │   data       │ │   compliance │ │   violations │ │   expense    │
        └──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
```

---

## Complete Request Flow

### 1️⃣ **User sends message via Streamlit**
```python
# frontend/pages/0_Ask_SAFARI_AI.py
POST http://127.0.0.1:8000/ai/chat
{
    "session_id": "user_123",
    "message": "What is budgeting?"
}
```

### 2️⃣ **FastAPI routes to AI Router**
```python
# backend/main.py
app.include_router(ai_router.router)  # Registers /ai endpoints
```

### 3️⃣ **AI Router receives request**
```python
# backend/routers/ai_router.py
@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(req: ChatRequest):
    result = brain.chat(
        session_id=req.session_id,
        user_message=req.message,
        budget_df=budget_df,
        tender_df=tender_df,
        expense_df=expense_df,
        ppra_rates=ppra_rates
    )
```

### 4️⃣ **SafariBrainAI orchestrates everything** ✨
```python
# backend/brain/agent.py - THE ORCHESTRATOR
class SafariBrainAI:
    def chat(self, session_id, user_message, **data_context):
        # Step A: Get or create conversation session
        context = self.get_or_create_session(session_id)
        
        # Step B: Add user message to history
        context.add_message("user", user_message)
        
        # Step C: Detect intent
        intent = self.understand_intent(user_message, context)
        
        # Step D: Route to handler based on intent
        if intent == "budget":
            response = self._handle_budget_query(user_message, context)
        elif intent == "procurement":
            response = self._handle_procurement_query(user_message, context)
        elif intent == "expense":
            response = self._handle_expense_query(user_message, context)
        elif intent == "cross":
            response = self._handle_cross_channel_query(user_message, context)
        else:  # "general"
            response = self._handle_general_query(user_message, context)
        
        # Step E: Save response to history
        context.add_message("assistant", response["summary"])
        
        # Step F: Return result
        return {
            "session_id": session_id,
            "intent": intent,
            "response": response,
            "conversation_length": len(context.history)
        }
```

### 5️⃣ **Handler processes the query**
```python
# Example: Budget query
def _handle_budget_query(self, user_message, context):
    budget_df = context.data_context.get("budget_df")
    
    if budget_df is None or budget_df.empty:
        return {"summary": "Please upload budget data"}
    
    result = self.run_budget_analysis(budget_df, ...)
    return result

def run_budget_analysis(self, budget_df, ppra_rates, geolocator):
    model = BudgetAnalyzer(budget_df)  # ◄─ Calls domain model
    results = model.run_all_checks(ppra_rates, geolocator)
    return {"summary": self.summarize_results("Budget", results), ...}
```

### 6️⃣ **Domain Model analyzes data**
```python
# backend/models/budget_model.py
class BudgetAnalyzer:
    def run_all_checks(self, ppra_rates, geolocator):
        # Actual financial analysis logic
        inflated = self.detect_inflated_items(ppra_rates)
        duplicates = self.detect_duplicate_items()
        bad_geo = self.detect_invalid_geolocation(geolocator)
        return {
            "inflated": inflated,
            "duplicates": duplicates,
            "invalid_geo": bad_geo
        }
```

### 7️⃣ **Response returns to user**
```json
{
    "session_id": "user_123",
    "intent": "general",
    "response": {
        "summary": "Budgeting is the process of creating a plan...",
        "raw": {...}
    },
    "conversation_length": 1
}
```

---

## Key Components

| Component | File | Purpose |
|-----------|------|---------|
| **Entry Point** | `backend/routers/ai_router.py` | Receives HTTP requests |
| **Orchestrator** | `backend/brain/agent.py` (SafariBrainAI) | Routes to right model, maintains context |
| **Budget Model** | `backend/models/budget_model.py` | Analyzes budget data |
| **Procurement Model** | `backend/models/procurement_model.py` | Analyzes tender data |
| **Expense Model** | `backend/models/expense_model.py` | Analyzes expense claims |
| **Cross-Channel** | `backend/models/risk_engine.py` | Correlates all three |
| **LLM Provider** | `backend/utils/llm_provider.py` | Ollama or OpenAI integration |

---

## Summary

**The entry point is `/ai/chat` endpoint in `ai_router.py`**, which calls:
- ✅ **SafariBrainAI.chat()** - The orchestrator that:
  1. Maintains conversation context
  2. Detects intent (budget, procurement, expense, cross, general)
  3. Routes to appropriate model/handler
  4. Returns response

This is the **brain** of your system - it decides what to do with every user query!

