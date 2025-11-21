# Quick Reference: Request Flow

## Entry Point Chain

```
User in Streamlit
    ↓
POST http://localhost:8000/ai/chat
    ↓
backend/routers/ai_router.py :: @router.post("/chat")
    ↓
brain = SafariBrainAI()
    ↓
result = brain.chat(session_id, user_message, ...)
    ↓
Return ChatResponse
    ↓
Display in Streamlit
```

---

## Where Things Happen

### 1. API Endpoint Entry
**File:** `backend/routers/ai_router.py`
```python
@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(req: ChatRequest):
    # This is where ALL requests come in
    result = brain.chat(...)
    return ChatResponse(...)
```

### 2. Intent Detection & Routing
**File:** `backend/brain/agent.py` (SafariBrainAI class)
```python
def chat(self, session_id: str, user_message: str, **data_context):
    intent = self.understand_intent(user_message)  # Detects: budget/procurement/expense/cross/general
    
    if intent == "budget":
        response = self._handle_budget_query(user_message, context)
    elif intent == "procurement":
        response = self._handle_procurement_query(user_message, context)
    elif intent == "expense":
        response = self._handle_expense_query(user_message, context)
    elif intent == "cross":
        response = self._handle_cross_channel_query(user_message, context)
    else:
        response = self._handle_general_query(user_message, context)  # LLM goes here!
```

### 3. Domain Model Execution
**Files:** `backend/models/`
```python
# Budget analyzer
budget_model.py :: BudgetAnalyzer.run_all_checks()

# Procurement analyzer
procurement_model.py :: ProcurementAnalyzer.run_all_checks()

# Expense analyzer
expense_model.py :: ExpenseAnalyzer.run_all_checks()

# Cross-channel correlation
risk_engine.py :: CrossChannelEngine.correlate_*()
```

### 4. LLM Integration (For General Questions)
**File:** `backend/utils/llm_provider.py` (via `_handle_general_query`)
```python
def _handle_general_query(self, user_message, context):
    response_text = self._generate_help_response(user_message, context)
    
    def _generate_help_response(self, user_message, context):
        llm = get_llm()  # Gets Ollama or OpenAI
        response = llm.generate_response(
            user_message=user_message,
            conversation_history=context.history,
            ...
        )
```

---

## Add New Query Type (Example)

To add a new query type (e.g., "risk assessment"):

```python
# 1. Add to understand_intent() in agent.py
def understand_intent(self, text):
    if "risk" in text.lower():
        return "risk"
    ...

# 2. Add handler
def _handle_risk_query(self, user_message, context):
    # Get data
    budget_df = context.data_context.get("budget_df")
    
    # Call model
    result = self.run_risk_analysis(budget_df)
    return result

# 3. Call handler from chat()
def chat(self, session_id, user_message, **data_context):
    ...
    if intent == "risk":
        response = self._handle_risk_query(user_message, context)
    ...

# 4. Create risk_engine.py model if needed
# File: backend/models/risk_engine.py
class RiskAnalyzer:
    def run_all_checks(self):
        # Your analysis logic
        pass
```

---

## Testing the Flow

### Test with curl
```bash
curl -X POST http://localhost:8000/ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "test_user",
    "message": "What is budgeting?",
    "budget": []
  }'
```

### Test in Python
```python
from backend.brain.agent import SafariBrainAI
import pandas as pd

agent = SafariBrainAI()
response = agent.chat(
    session_id="test",
    user_message="What is budgeting?",
    budget_df=pd.DataFrame(),
    ppra_rates=pd.DataFrame()
)
print(response)
```

### Test in Streamlit
1. Go to http://localhost:8501/Ask_SAFARI_AI
2. Type your question
3. Watch it flow through the system!

---

## Summary

| Question | Answer |
|----------|--------|
| **Where do requests enter?** | `/ai/chat` endpoint in `ai_router.py` |
| **What orchestrates everything?** | `SafariBrainAI` class in `agent.py` |
| **How does it decide what to do?** | `understand_intent()` method detects intent, then routes |
| **Where's the actual analysis?** | Domain models in `backend/models/` |
| **Where's the LLM?** | `llm_provider.py` called from `_handle_general_query()` |
| **How's conversation maintained?** | `ConversationContext` object stores history & session state |

