# SAFARI AI - Quick Reference Card

## Entry Point
```
HTTP Request:  POST http://localhost:8000/ai/chat

File:          backend/routers/ai_router.py
Endpoint:      @router.post("/chat")
Main Class:    SafariBrainAI (backend/brain/agent.py)
Main Method:   def chat(session_id, user_message, ...)
```

---

## Request Structure
```json
{
    "session_id": "user_123",
    "message": "Your question here",
    "budget": [],
    "tenders": [],
    "expenses": []
}
```

---

## Response Structure
```json
{
    "session_id": "user_123",
    "intent": "budget|procurement|expense|cross|general",
    "summary": "Response text",
    "raw": {},
    "conversation_length": 2
}
```

---

## Intent Detection
```
"budget" or "budgeting" → BUDGET intent
"tender", "procurement", "bid" → PROCUREMENT intent
"expense", "claim", "reimburs" → EXPENSE intent
"cross", "correlate", "compare" → CROSS intent
Anything else → GENERAL intent
```

---

## Query Routing
```
SafariBrainAI.chat()
    ├─ Detects Intent
    │
    ├─ if budget
    │   └─ _handle_budget_query()
    │       └─ BudgetAnalyzer.run_all_checks()
    │
    ├─ if procurement
    │   └─ _handle_procurement_query()
    │       └─ ProcurementAnalyzer.run_all_checks()
    │
    ├─ if expense
    │   └─ _handle_expense_query()
    │       └─ ExpenseAnalyzer.run_all_checks()
    │
    ├─ if cross
    │   └─ _handle_cross_channel_query()
    │       └─ CrossChannelEngine.correlate_*()
    │
    └─ if general
        └─ _handle_general_query()
            └─ LLMProvider.generate_response()
                ├─ Ollama (local)
                └─ OpenAI (cloud)
```

---

## Key Files
```
backend/
├── main.py                          ← FastAPI entry point
├── routers/
│   └── ai_router.py                 ← API endpoints (ENTRY)
├── brain/
│   └── agent.py                     ← SafariBrainAI (ORCHESTRATOR)
├── models/
│   ├── budget_model.py
│   ├── procurement_model.py
│   ├── expense_model.py
│   └── risk_engine.py
└── utils/
    └── llm_provider.py              ← Ollama/OpenAI wrapper

frontend/
└── pages/
    └── 0_Ask_SAFARI_AI.py           ← User interface
```

---

## Session Management
```python
# Each user gets a ConversationContext
context = SafariBrainAI.get_or_create_session(session_id)

# Context stores:
context.history          # All messages
context.data_context     # Budget/tender/expense CSVs
context.last_intent      # Previous intent
context.analysis_results # Cached results
```

---

## LLM Integration
```python
# When intent is "general", uses LLM:
llm = get_llm()

response = llm.generate_response(
    user_message="What is budgeting?",
    conversation_history=[...],
    system_prompt="You are SAFARI AI...",
    max_tokens=400
)

# Provider: Ollama (free, local) or OpenAI (paid)
```

---

## How to Add New Intent
```python
# 1. Update understand_intent()
if "risk" in text_lower:
    return "risk"

# 2. Add handler in chat()
elif intent == "risk":
    response = self._handle_risk_query(user_message, context)

# 3. Create handler method
def _handle_risk_query(self, user_message, context):
    return self.run_risk_analysis(...)

# 4. Create model (if needed)
# backend/models/risk_model.py
```

---

## Testing
```bash
# Test with curl
curl -X POST http://localhost:8000/ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "test",
    "message": "What is budgeting?",
    "budget": []
  }'

# Test in Python
from backend.brain.agent import SafariBrainAI
agent = SafariBrainAI()
response = agent.chat(
    session_id="test",
    user_message="What is budgeting?",
    budget_df=pd.DataFrame()
)

# Test in Streamlit
# Open http://localhost:8501/Ask_SAFARI_AI
```

---

## Common Issues

| Issue | Solution |
|-------|----------|
| "Cannot connect to backend" | `uvicorn backend.main:app --host 127.0.0.1 --port 8000` |
| "No LLM response" | `ollama serve` or add OpenAI API key to `.env` |
| "No budget data loaded" | Upload CSV file via file uploader in UI |
| "Intent not detected" | Check keyword matching in `understand_intent()` |

---

## Environment Setup
```bash
# Backend server
cd /home/anyoshe/Desktop/safari_ai
source venv/bin/activate
uvicorn backend.main:app --host 127.0.0.1 --port 8000

# Frontend
cd /home/anyoshe/Desktop/safari_ai
source venv/bin/activate
streamlit run frontend/app.py

# Ollama (in separate terminal)
ollama serve
```

---

## API Endpoints
```
POST   /ai/chat                    ← Main chatbot
GET    /ai/conversation/{id}       ← Get history
POST   /ai/clear-session/{id}      ← Clear session
POST   /ai/ask                     ← Legacy endpoint
GET    /ai/sample-data             ← Get test data
```

---

## System Flow (One-Liner)
```
User Message → /ai/chat → SafariBrainAI → Intent Detection → 
Domain Model OR LLM → Response → Streamlit Display
```

