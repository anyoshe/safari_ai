# SAFARI AI Chatbot System

## Overview

SAFARI AI is an intelligent financial analysis chatbot that maintains conversation context and intelligently routes queries to domain-specific models for **budget analysis**, **procurement auditing**, **expense verification**, and **cross-channel risk detection**.

### Key Features

✅ **Multi-turn Conversation** - Maintains full conversation history and context  
✅ **Intelligent Intent Detection** - Understands user intent and routes to appropriate models  
✅ **Domain-Specific Analysis** - Calls budget, procurement, expense, and cross-channel models  
✅ **Session Management** - Unique session IDs for concurrent user conversations  
✅ **FastAPI Backend** - RESTful endpoints for integration  
✅ **Streamlit Frontend** - User-friendly chat interface with file upload  

---

## Architecture

### Components

```
backend/
├── brain/
│   └── agent.py              # SafariBrainAI with ConversationContext
├── models/
│   ├── budget_model.py       # Budget analysis engine
│   ├── procurement_model.py  # Procurement/tender analysis
│   ├── expense_model.py      # Expense/claim auditing
│   └── risk_engine.py        # Cross-channel correlation
├── routers/
│   └── ai_router.py          # FastAPI endpoints (/chat, /conversation, etc.)
└── main.py                   # FastAPI app setup

frontend/
└── 5_AI_Chatbot.py          # Streamlit chatbot interface
```

### Data Flow

```
User Message
    ↓
Session Context (ConversationContext)
    ↓
Intent Detection (understand_intent)
    ↓
Route to Handler (_handle_budget_query, etc.)
    ↓
Call Domain Model (BudgetAnalyzer, ProcurementAnalyzer, etc.)
    ↓
Generate Response & Store in History
    ↓
Return to User
```

---

## How It Works

### 1. Conversation Management

**ConversationContext** maintains:
- Full message history (user + assistant)
- Data context (budget_df, tender_df, expense_df, rates, APIs)
- Last detected intent (for contextual follow-ups)
- Analysis results cache

```python
class ConversationContext:
    def __init__(self, session_id):
        self.session_id = session_id
        self.history = []  # All messages
        self.data_context = {...}  # Current data
        self.last_intent = None
```

### 2. Intent Detection

The chatbot understands:
- **Budget** queries: "analyze budget", "budget analysis", "budgeting"
- **Procurement** queries: "tender", "procurement", "bid", "vendor"
- **Expense** queries: "expense", "claim", "reimburs", "staff cost"
- **Cross-Channel** queries: "cross", "correlate", "compare", "all channels"
- **General** queries: help, how-to, feature explanation

```python
def understand_intent(text, context=None):
    # Detects primary intent from keywords
    # Falls back to last_intent for contextual queries
```

### 3. Multi-turn Dialogue

Each turn:
1. **Receive** user message
2. **Load** data context (budget_df, tenders, expenses)
3. **Detect** intent
4. **Route** to appropriate handler
5. **Call** domain model
6. **Store** response in history
7. **Return** to user

Example conversation:

```
User: "Can you analyze our budget?"
→ Intent: budget
→ Call: run_budget_analysis(budget_df, ppra_rates, geolocator)
→ Response: "All Budget checks passed. No issues detected."

User: "What about the tenders?"
→ Intent: procurement (contextual)
→ Call: run_procurement_analysis(tender_df, ppra_rates)
→ Response: "All Procurement checks passed..."

User: "Cross-check all three"
→ Intent: cross
→ Call: run_cross_analysis(budget_df, tender_df, expense_df)
→ Response: "Cross-channel analysis shows..."
```

---

## API Endpoints

### Chat Endpoint (NEW)

**`POST /ai/chat`**

Request:
```json
{
  "session_id": "user_123",
  "message": "Analyze my budget",
  "budget": [{...}],
  "tenders": [{...}],
  "expenses": [{...}]
}
```

Response:
```json
{
  "session_id": "user_123",
  "intent": "budget",
  "summary": "All Budget checks passed...",
  "raw": {...},
  "conversation_length": 2
}
```

### Conversation History

**`GET /ai/conversation/{session_id}`**

Returns:
```json
{
  "session_id": "user_123",
  "history": [
    {"role": "user", "content": "...", "timestamp": "..."},
    {"role": "assistant", "content": "...", "timestamp": "..."}
  ],
  "last_intent": "budget",
  "message_count": 4
}
```

### Clear Session

**`POST /ai/clear-session/{session_id}`**

Clears conversation history for a session.

### Sample Data

**`GET /ai/sample-data`**

Returns sample CSV data for testing.

### Legacy Endpoint (Backward Compatible)

**`POST /ai/ask`** - Single-shot analysis (no history)

---

## Running the Chatbot

### Option 1: Streamlit Frontend

```bash
cd /home/anyoshe/Desktop/safari_ai
streamlit run frontend/5_AI_Chatbot.py
```

Access at: `http://localhost:8501`

Features:
- Upload CSV files (Budget, Tenders, Expenses)
- Chat interface with full history
- Intent badges
- Detailed analysis expansion

### Option 2: FastAPI Backend

```bash
cd /home/anyoshe/Desktop/safari_ai
uvicorn backend.main:app --reload
```

Access at: `http://localhost:8000`

Swagger docs: `http://localhost:8000/docs`

### Option 3: Test Script

```bash
cd /home/anyoshe/Desktop/safari_ai
python test_chatbot.py
```

Outputs a multi-turn conversation demo.

---

## Usage Examples

### Example 1: Budget Analysis

```python
brain = SafariBrainAI()

response = brain.chat(
    session_id="user_001",
    user_message="Can you analyze our budget?",
    budget_df=budget_data,
    ppra_rates=ppra_data,
    geolocator=geo_validator
)

print(response["response"]["summary"])
# Output: "All Budget checks passed. No issues detected."
```

### Example 2: Contextual Follow-up

```python
# First message
response = brain.chat(
    session_id="user_001",
    user_message="Check the budget",
    budget_df=budget_data
)

# Follow-up (contextually understands "that" = budget)
response = brain.chat(
    session_id="user_001",
    user_message="Any major issues with that?",
    budget_df=budget_data
)
```

### Example 3: API Call via curl

```bash
curl -X POST "http://localhost:8000/ai/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user_123",
    "message": "Analyze my budget",
    "budget": [
      {"item": "Project A", "amount": 1000, "location": "Nairobi"}
    ]
  }'
```

---

## Data Requirements

### Budget CSV

| Column | Type | Required |
|--------|------|----------|
| item | string | Yes |
| project_name | string | Yes |
| amount | float | Yes |
| location | string | Yes |
| project_code | string | No |
| budget_location | string | No |

### Tender CSV

| Column | Type | Required |
|--------|------|----------|
| tender_id | int | Yes |
| item | string | Yes |
| project_name | string | Yes |
| amount | float | Yes |
| bid_price | float | Yes |
| tax_compliant | bool | Yes |
| documents_complete | bool | Yes |
| project_code | string | No |
| tender_location | string | No |
| geolocation_match | bool | No |

### Expense CSV

| Column | Type | Required |
|--------|------|----------|
| expense_id | int | Yes |
| project_name | string | Yes |
| project_code | string | No |
| staff_id | int | Yes |
| date | string | Yes |
| purpose | string | Yes |
| invoice_number | string | Yes |
| destination | string | Yes |
| claimed_amount | float | Yes |

---

## Configuration & Customization

### Add Custom Intent

Edit `backend/brain/agent.py` → `understand_intent()`:

```python
def understand_intent(self, text, context=None):
    if "my_keyword" in text.lower():
        return "my_custom_intent"
    # ...
```

Then add handler:

```python
def _handle_my_custom_query(self, user_message, context):
    # Custom logic
    return {"summary": "...", "raw": {}}
```

### Integrate External LLM

Edit `_handle_general_query()` or `_generate_help_response()` to call OpenAI/Anthropic:

```python
def _generate_help_response(self, user_message, context):
    # Option: Call OpenAI API
    response = openai.ChatCompletion.create(...)
    return response.choices[0].message.content
```

### Add Custom Validation

Create mock or real implementations:

```python
class CustomGeolocator:
    def validate(self, location):
        # Real geolocation API call
        return ...

context.set_data_context(geolocator=CustomGeolocator())
```

---

## Testing

### Run Tests

```bash
# Test multi-turn chatbot
python test_chatbot.py

# Run existing test suite
python test_brain_ai.py
```

### Test Session Persistence

```python
brain = SafariBrainAI()

# Message 1
r1 = brain.chat("session_1", "Analyze budget", budget_df=df1)
# Message 2
r2 = brain.chat("session_1", "What about tenders?", tender_df=df2)

# Both messages in history
hist = brain.get_or_create_session("session_1")
print(len(hist.history))  # 4 (2 user + 2 assistant)
```

---

## Performance & Optimization

### Session Cleanup

For long-running services, periodically clear inactive sessions:

```python
# In a scheduled task or background job
for session_id in list(brain.conversations.keys()):
    if session_is_inactive(session_id):
        del brain.conversations[session_id]
```

### Caching Analysis Results

Store results to avoid re-analysis:

```python
context.analysis_results["budget_analysis"] = result
# Retrieve: context.analysis_results.get("budget_analysis")
```

---

## Roadmap

**Phase 2 (Optional Enhancements)**:
- [ ] Integration with OpenAI GPT / Anthropic Claude
- [ ] Document Q&A (RAG with PDF/CSV documents)
- [ ] Real-time dashboard with alerts
- [ ] Export reports (PDF, Excel)
- [ ] Database persistence (PostgreSQL)
- [ ] User authentication & multi-tenant support
- [ ] Webhook integrations (Slack, Teams, email)

---

## Troubleshooting

### Issue: "No data loaded"

**Solution**: Upload CSV files via Streamlit UI or pass data in API request.

### Issue: Intent Not Detected

**Solution**: Check `understand_intent()` keywords match your query. Add more keywords if needed.

### Issue: Model Errors (KeyError on column names)

**Solution**: Ensure CSV columns match expected schema (see Data Requirements above).

### Issue: Slow Response

**Solution**: Data is being re-analyzed each turn. Implement caching or pre-load data in session startup.

---

## Files Changed

### New Files
- `test_chatbot.py` - Multi-turn chatbot test script
- `frontend/5_AI_Chatbot.py` - Streamlit chatbot UI

### Modified Files
- `backend/brain/agent.py` - Enhanced with ConversationContext, chat(), multi-turn support
- `backend/routers/ai_router.py` - Added `/chat`, `/conversation`, `/clear-session` endpoints

### Unchanged (Compatible)
- `backend/models/*` - All domain models unchanged
- `backend/main.py` - No changes needed
- `test_brain_ai.py` - Still works with legacy `handle_request()`

---

## Support

For issues or questions:
1. Check this README
2. Review example scripts (`test_chatbot.py`)
3. Check FastAPI docs: `http://localhost:8000/docs`
4. Review code comments in `agent.py`

---

**SAFARI AI v1.0** | Built for financial analysis & compliance intelligence
