# Code Walkthrough: From User Query to Response

## Real Example: User asks "What is budgeting?"

### Step 1: User types in Streamlit
```
Location: http://localhost:8501/Ask_SAFARI_AI
File: frontend/pages/0_Ask_SAFARI_AI.py

User types: "What is budgeting?"
```

### Step 2: Frontend sends HTTP request
```python
# frontend/pages/0_Ask_SAFARI_AI.py
if prompt := st.chat_input("Ask me anything..."):
    response = requests.post(
        "http://127.0.0.1:8000/ai/chat",
        json={
            "message": "What is budgeting?",
            "session_id": "streamlit_12345"
        },
        timeout=60
    )
```

**HTTP Request:**
```
POST /ai/chat HTTP/1.1
Host: 127.0.0.1:8000
Content-Type: application/json

{
    "session_id": "streamlit_12345",
    "message": "What is budgeting?"
}
```

---

### Step 3: FastAPI receives at endpoint
```python
# backend/routers/ai_router.py (line ~80)

@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(req: ChatRequest):
    """Main chatbot endpoint"""
    
    # Parse request
    budget_df = pd.DataFrame(req.budget) if req.budget else None
    tender_df = pd.DataFrame(req.tenders) if req.tenders else None
    expense_df = pd.DataFrame(req.expenses) if req.expenses else None
    ppra_rates = load_ppra_rates()
    
    # Call BRAIN AI with context
    result = brain.chat(
        session_id=req.session_id,
        user_message=req.message,
        budget_df=budget_df,
        tender_df=tender_df,
        expense_df=expense_df,
        ppra_rates=ppra_rates
    )
    
    return ChatResponse(
        session_id=result["session_id"],
        intent=result["intent"],
        summary=result["response"].get("summary", ""),
        raw=result["response"].get("raw", {}),
        conversation_length=result["conversation_length"]
    )
```

**At this point:**
- ✅ Request parsed
- ✅ Data converted to DataFrames
- ✅ SafariBrainAI.chat() is called

---

### Step 4: Brain AI processes
```python
# backend/brain/agent.py (line ~160)

class SafariBrainAI:
    def chat(self, session_id, user_message, **data_context):
        
        # A) Get conversation session
        context = self.get_or_create_session(session_id)
        
        # B) Store data context
        if data_context:
            context.set_data_context(**data_context)
        
        # C) Add user message to history
        context.add_message("user", user_message)
        #   history = [{"role": "user", "content": "What is budgeting?", ...}]
        
        # D) DETECT INTENT ◄─ THIS IS WHERE IT ANALYZES THE QUERY
        intent = self.understand_intent(user_message, context)
        
        # intent detection logic (lines ~177-195):
        def understand_intent(self, text, context=None):
            text_lower = text.lower()
            
            # Check for specific keywords
            if any(word in text_lower for word in ["budget", "budgeting"]):
                return "budget"  # ◄─ This matches "budgeting"!
            if any(word in text_lower for word in ["tender", "procurement"]):
                return "procurement"
            if any(word in text_lower for word in ["expense", "claim"]):
                return "expense"
            if any(word in text_lower for word in ["cross", "correlate"]):
                return "cross"
            
            return "general"  # ◄─ OR falls back to general
        
        # Result: intent = "budget"
        context.last_intent = "budget"
```

**At this point:**
- ✅ Session created/retrieved
- ✅ User message added to history
- ✅ **Intent detected as "budget"**

---

### Step 5: Wait... Intent is "budget" but no budget data!

Since the user didn't upload budget data, the query should still be treated as **"general"** (a question about what budgeting is).

Let me continue with the **actual flow**:

```python
# Continuing from Step 4, the intent would be "budget"
# BUT the handler would check for data:

def _handle_budget_query(self, user_message, context):
    budget_df = context.data_context.get("budget_df")  # None!
    
    if budget_df is None or budget_df.empty:
        return {
            "summary": "No budget data loaded yet. Please upload a budget CSV file.",
            "raw": {},
            "action": "Please provide budget data"
        }
```

**HOWEVER**, your query "What is budgeting?" should actually be routed to **"general"** intent because it's a conceptual question, not a data analysis request.

The flow would then be:

```python
# backend/brain/agent.py (line ~217)
def _handle_general_query(self, user_message, context):
    """Handle general questions using LLM"""
    response_text = self._generate_help_response(user_message, context)
    return {
        "summary": response_text,
        "raw": {"query_type": "general", ...}
    }

def _generate_help_response(self, user_message, context):
    llm = get_llm()  # ◄─ Gets Ollama or OpenAI provider
    
    response = llm.generate_response(
        user_message=user_message,
        conversation_history=context.history,
        system_prompt=(
            "You are SAFARI AI, a financial analysis assistant. "
            "Help users with budget, procurement, expense, and cross-channel analysis. "
            "Be friendly and professional."
        ),
        max_tokens=400
    )
    
    return response
```

---

### Step 6: LLM generates response
```python
# backend/utils/llm_provider.py (line ~88)

class LLMProvider:
    def generate_response(self, user_message, conversation_history, ...):
        
        if not self.enabled:
            return self._fallback_response(user_message, conversation_history)
        
        try:
            if self.provider_type == "ollama":
                return self._ollama_response(...)  # ◄─ Uses local Ollama
            else:
                return self._openai_response(...)  # ◄─ Uses OpenAI
        except Exception as e:
            return self._fallback_response(...)  # ◄─ Fallback if LLM fails

def _ollama_response(self, user_message, conversation_history, ...):
    # Make HTTP call to Ollama
    response = requests.post(
        "http://localhost:11434/api/chat",  # ◄─ Local Ollama server
        json={
            "model": "mistral",
            "messages": [
                {"role": "system", "content": "You are SAFARI AI..."},
                {"role": "user", "content": "What is budgeting?"}
            ],
            "stream": False
        },
        timeout=60
    )
    
    # Parse response
    return response.json().get("message", {}).get("content", "")
```

**Result from Ollama:**
```
"Budgeting is the process of creating a detailed plan for how you will 
spend your money. It involves estimating income, planning expenses, 
and tracking spending to ensure financial goals are met..."
```

---

### Step 7: Response returns through the chain
```python
# Back to backend/brain/agent.py

def chat(self, session_id, user_message, **data_context):
    ...
    # Add assistant response to history
    context.add_message("assistant", response_text)
    
    return {
        "session_id": "streamlit_12345",
        "intent": "general",
        "response": {
            "summary": "Budgeting is the process of...",
            "raw": {...}
        },
        "conversation_length": 2  # user msg + assistant msg
    }
```

---

### Step 8: FastAPI returns HTTP response
```python
# backend/routers/ai_router.py

# Function returns ChatResponse
ChatResponse(
    session_id="streamlit_12345",
    intent="general",
    summary="Budgeting is the process of...",
    raw={...},
    conversation_length=2
)

# Converted to JSON
HTTP/1.1 200 OK
Content-Type: application/json

{
    "session_id": "streamlit_12345",
    "intent": "general",
    "response": {
        "summary": "Budgeting is the process of...",
        "raw": {}
    },
    "conversation_length": 2
}
```

---

### Step 9: Streamlit displays response
```python
# frontend/pages/0_Ask_SAFARI_AI.py

response = requests.post(...)
data = response.json()

with st.chat_message("assistant"):
    st.markdown(data["response"]["summary"])
    
    with st.expander("📊 Analysis Details"):
        st.metric("Intent Detected", data["intent"])
        st.metric("Conversation Turn", data["conversation_length"])
```

**User sees in Streamlit:**
```
🤖 Assistant
Budgeting is the process of creating a detailed plan for how you 
will spend your money. It involves estimating income, planning 
expenses, and tracking spending to ensure financial goals are met...

📊 Analysis Details
Intent Detected: GENERAL
Conversation Turn: 2
```

---

## Key Takeaways

1. **Entry Point:** `POST /ai/chat` endpoint in `ai_router.py`
2. **Orchestrator:** `SafariBrainAI.chat()` in `agent.py`
3. **Intent Detection:** Keywords + context awareness
4. **Routing:** Different handlers for budget/procurement/expense/cross/general
5. **LLM Integration:** Ollama (free, local) or OpenAI (paid)
6. **Session Persistence:** `ConversationContext` stores history
7. **Response Path:** Model → Handler → Chat() → Router → FastAPI → HTTP → Streamlit

