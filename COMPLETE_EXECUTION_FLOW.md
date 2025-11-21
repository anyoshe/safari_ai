# 🦁 SAFARI AI - Complete Execution Flow Guide

## Your AI Understanding

### What You Want:
1. **User inputs a question** ✓
2. **Brain understands what they want** ✓
3. **Routes to appropriate handler**:
   - General question → Call LLM/OpenAI for natural response ✓
   - Domain question → Route to specific model with pre-trained data ✓
4. **Model analyzes** using existing data ✓
5. **Brain refines** model output ✓
6. **User gets answer** ✓

### How It Works In Your Codebase

---

## 1. ENTRY POINT: User Inputs Question

### Location: `frontend/app.py` or `frontend/pages/5_AI_Chatbot.py`

```python
# frontend/pages/5_AI_Chatbot.py (Local Direct)
# ═════════════════════════════════════════════════════════════════

user_input = st.chat_input("Ask me about your budget, tenders, or expenses...")

if user_input:
    # User asks: "Are there duplicate budget items?"
    
    # Prepare data context
    data_context = {
        "budget": budget_df,
        "procurement": tender_df,
        "expense": expense_df,
        "ppra_rates": ppra_rates,
        "src_rates": src_rates
    }
    
    # Call brain
    result = st.session_state.brain.chat(
        session_id=st.session_state.session_id,
        user_message=user_input,  # ← User's question goes here
        **data_context
    )
```

---

## 2. BRAIN RECEIVES & UNDERSTANDS

### Location: `backend/brain/agent.py` → `SafariBrainAI.chat()`

```python
# backend/brain/agent.py
# ═════════════════════════════════════════════════════════════════

class SafariBrainAI:
    def chat(self, session_id: str, user_message: str, **data_context):
        """
        STEP 1: Get/Create Session
        """
        context = self.get_or_create_session(session_id)
        # Context stores conversation history & data
        
        """
        STEP 2: Store User Data Context
        """
        if data_context:
            context.set_data_context(**data_context)
        # Now context has access to:
        # - budget_df
        # - tender_df  
        # - expense_df
        # - ppra_rates
        # - etc.
        
        """
        STEP 3: Add User Message to History
        """
        context.add_message("user", user_message)
        # History: [{"role": "user", "content": "Are there duplicate budget items?"}]
        
        """
        STEP 4: DETECT INTENT
        """
        intent = self.understand_intent(user_message, context)
        # For "Are there duplicate budget items?" 
        # → detect "budget" keyword
        # → intent = "budget"
        
        context.last_intent = intent
        
        """
        STEP 5: ROUTE TO HANDLER
        """
        if intent == "budget":
            response = self._handle_budget_query(user_message, context)
        elif intent == "procurement":
            response = self._handle_procurement_query(user_message, context)
        elif intent == "expense":
            response = self._handle_expense_query(user_message, context)
        elif intent == "cross":
            response = self._handle_cross_channel_query(user_message, context)
        else:
            response = self._handle_general_query(user_message, context)
        
        """
        STEP 6: ADD RESPONSE TO HISTORY
        """
        context.add_message("assistant", response.get("summary", ""))
        
        """
        STEP 7: RETURN TO FRONTEND
        """
        return {
            "session_id": session_id,
            "intent": intent,
            "response": response,
            "conversation_length": len(context.history)
        }
```

---

## 3. HANDLER PROCESSES (Example: Budget Query)

### Location: `backend/brain/agent.py` → `_handle_budget_query()`

```python
# backend/brain/agent.py
# ═════════════════════════════════════════════════════════════════

def _handle_budget_query(self, user_message: str, context: ConversationContext):
    """
    Budget query handler
    """
    
    # Get budget data from context
    budget_df = context.data_context.get("budget_df")
    ppra_rates = context.data_context.get("ppra_rates")
    geolocator = context.data_context.get("geolocator")
    
    # Check: Do we have data?
    if budget_df is None or budget_df.empty:
        return {
            "summary": "No budget data loaded yet. Please upload a budget CSV file.",
            "raw": {},
            "action": "Please provide budget data"
        }
    
    # Data available → Call model
    try:
        result = self.run_budget_analysis(budget_df, ppra_rates, geolocator)
        return result
    except Exception as e:
        return {
            "summary": f"Error analyzing budget: {str(e)}",
            "raw": {},
            "error": True
        }

def run_budget_analysis(self, budget_df, ppra_rates, geolocator):
    """
    Create budget analyzer and run checks
    """
    # ╔═════════════════════════════════════════════════════════════╗
    # ║  STEP 1: Create BudgetAnalyzer with uploaded data          ║
    # ╚═════════════════════════════════════════════════════════════╝
    model = BudgetAnalyzer(budget_df)
    
    # ╔═════════════════════════════════════════════════════════════╗
    # ║  STEP 2: Run all checks (model has pre-trained logic)      ║
    # ╚═════════════════════════════════════════════════════════════╝
    results = model.run_all_checks(ppra_rates, geolocator)
    # Returns: {
    #   "duplicates": [...],
    #   "inflated": [...],
    #   "location_issues": [...]
    # }
    
    # ╔═════════════════════════════════════════════════════════════╗
    # ║  STEP 3: Summarize for human consumption                   ║
    # ╚═════════════════════════════════════════════════════════════╝
    return {
        "summary": self.summarize_results("Budget", results),
        # Example: "2 duplicates found, 1 inflated item detected"
        
        "raw": results
        # Full technical results for expandable view
    }
```

---

## 4. MODEL ANALYZES DATA

### Location: `backend/models/budget_model.py`

```python
# backend/models/budget_model.py
# ═════════════════════════════════════════════════════════════════

class BudgetAnalyzer:
    def __init__(self, df):
        self.df = df  # Uploaded budget CSV
    
    def run_all_checks(self, ppra_rates, geolocator):
        """
        Run ALL checks on budget data
        This is where pre-trained LOGIC lives
        """
        
        results = {
            "duplicates": self.check_duplicates(),
            "inflated": self.check_inflated_costs(ppra_rates),
            "location_issues": self.check_locations(geolocator)
        }
        
        return results
    
    def check_duplicates(self):
        """
        Check: Same project listed multiple times?
        Logic: Group by project_name, count > 1 = duplicate
        """
        duplicates = self.df[
            self.df.groupby('project_name')['project_name'].transform('count') > 1
        ]
        return duplicates.to_dict(orient="records")
    
    def check_inflated_costs(self, ppra_rates):
        """
        Check: Item cost > PPRA benchmark?
        Logic: Budget amount > PPRA rate = inflated
        """
        inflated = []
        for idx, row in self.df.iterrows():
            ppra_rate = ppra_rates[ppra_rates['item'] == row['item']]['ppra_rate'].values
            if ppra_rate and row['amount'] > ppra_rate[0]:
                inflated.append(row.to_dict())
        return inflated
    
    def check_locations(self, geolocator):
        """
        Check: Valid location data?
        Logic: Validate using geolocator
        """
        issues = []
        for idx, row in self.df.iterrows():
            if not geolocator.validate(row.get('location')):
                issues.append(row.to_dict())
        return issues
```

---

## 5. BRAIN REFINES RESULTS

### Location: `backend/brain/agent.py` → `summarize_results()`

```python
# backend/brain/agent.py
# ═════════════════════════════════════════════════════════════════

def summarize_results(self, label, results):
    """
    Take raw model output and make it human-friendly
    """
    parts = []
    
    # Count issues in each category
    for key, df in results.items():
        count = len(df)
        if count > 0:
            # "2 duplicates found"
            # "1 inflated item found"
            parts.append(f"{count} {key.replace('_', ' ')} found")
    
    # If no issues found
    if not parts:
        return f"All {label} checks passed. No issues detected."
    
    # If issues found
    return f"Issues detected: " + ", ".join(parts)
    # Example: "Issues detected: 2 duplicates found, 1 inflated item found"
```

### Optional: LLM Enhancement

```python
# backend/brain/agent.py (Optional enhancement)
# ═════════════════════════════════════════════════════════════════

def enhance_summary_with_llm(self, analysis_type: str, summary: str, raw_results: Dict):
    """
    OPTIONAL: If LLM available, add recommendations
    """
    try:
        llm = get_llm()  # Get Ollama or OpenAI
        if not llm.is_available():
            return summary  # No LLM, return plain summary
        
        # LLM enhances with natural language
        enhanced = llm.summarize_analysis(
            analysis_type="budget",
            findings=raw_results
        )
        # Returns: "I found 2 projects listed twice (Road X and Bridge Y),
        #           totaling $350,000 in potential duplicates. Additionally,
        #           stationery budget exceeds PPRA rate by 5x..."
        
        return enhanced if enhanced else summary
    
    except Exception:
        return summary  # Fallback to plain summary if LLM fails
```

---

## 6. RESPONSE SENT TO FRONTEND

### Complete Response Object:

```python
{
    "session_id": "session_12345",
    "intent": "budget",
    "response": {
        "summary": "2 duplicates found, 1 inflated item detected",
        "raw": {
            "duplicates": [
                {
                    "project_name": "Road Construction X",
                    "amount": 100000,
                    "location": "Nairobi"
                },
                {
                    "project_name": "Road Construction X",  # ← Duplicate!
                    "amount": 100000,
                    "location": "Nairobi"
                }
            ],
            "inflated": [
                {
                    "item": "Stationery",
                    "amount": 5000,
                    "ppra_rate": 1000  # ← 5x over!
                }
            ],
            "location_issues": []
        }
    },
    "conversation_length": 1
}
```

---

## 7. FRONTEND DISPLAYS RESPONSE

### Location: `frontend/pages/5_AI_Chatbot.py`

```python
# Display response
with st.chat_message("assistant"):
    # Show main response
    st.write(response["response"]["summary"])
    # "2 duplicates found, 1 inflated item detected"
    
    # Show intent badge
    intent_colors = {
        "budget": "🟦 Budget",
        "procurement": "🟩 Procurement",
        "expense": "🟨 Expense",
        "cross": "🟪 Cross-Channel",
        "general": "⬜ General"
    }
    st.caption(f"Intent: {intent_colors.get(response['intent'])}")
    # Shows: "🟦 Budget"
    
    # Show expandable detailed analysis
    with st.expander("📋 Detailed Analysis"):
        st.json(response["response"]["raw"])
        # User can expand to see:
        # {
        #   "duplicates": [...],
        #   "inflated": [...],
        #   "location_issues": [...]
        # }

# Add to chat history
st.session_state.messages.append({
    "role": "assistant",
    "content": response["response"]["summary"]
})
```

---

## 8. GENERAL QUERY (LLM)

### For Non-Domain Questions

```
User Input: "What is budgeting?"
                │
                ▼
Intent Detection: NO domain keywords found
Intent: "general"
                │
                ▼
_handle_general_query(user_message, context)
                │
                ▼
llm = get_llm()  # Detect available LLM
                │
        ┌───────┼───────┐
        │       │       │
        ▼       ▼       ▼
    OLLAMA   OPENAI   FALLBACK
    (Local)  (Cloud)  (Rules)
        │       │       │
        └───────┼───────┘
                │
                ▼
    LLM generates response:
    
    "Budgeting is the process of planning and 
     allocating financial resources. In government:
     • Ensures accountability
     • Prevents fraud
     • Optimizes resource use
     
     SAFARI AI helps you:
     1. Detect budget anomalies
     2. Identify compliance issues
     3. Make data-driven decisions"
```

---

## Complete Example: User Journey

```
═══════════════════════════════════════════════════════════════════
USER JOURNEY: Budget Analysis
═══════════════════════════════════════════════════════════════════

1. USER UPLOADS FILES
   ┌─────────────────────────────────┐
   │ Streamlit File Uploader         │
   │ [📁 Upload Budget CSV ...]      │
   │                                 │
   │ ✓ budget_2024.csv uploaded      │
   │ ✓ 150 rows loaded               │
   └─────────────────────────────────┘
                │
                ▼
   Session stores: context.data_context["budget_df"]

2. USER TYPES QUESTION
   ┌─────────────────────────────────┐
   │ 💬 Chat Input                   │
   │ ┌──────────────────────────────┐│
   │ │ "Any duplicate budget items?"││
   │ │[SEND ↗️]                     ││
   │ └──────────────────────────────┘│
   └─────────────────────────────────┘
                │
                ▼
   Sent to: SafariBrainAI.chat()

3. BRAIN PROCESSES
   SafariBrainAI {
     session_id: "session_abc123"
     user_message: "Any duplicate budget items?"
     context: {
       budget_df: [150 rows]
       ppra_rates: [...]
       geolocator: GeoValidator()
       history: [first message]
     }
   }
                │
                ▼
   ╔═════════════════════════╗
   ║ Intent Detection        ║
   ║ "budget" in message     ║
   ║ → intent = "budget"     ║
   ╚═════════════════════════╝
                │
                ▼
   ╔═════════════════════════╗
   ║ Data Check              ║
   ║ budget_df loaded?       ║
   ║ → YES, proceed          ║
   ╚═════════════════════════╝
                │
                ▼
   ╔═════════════════════════╗
   ║ Model Routing           ║
   ║ BudgetAnalyzer()        ║
   ╚═════════════════════════╝

4. MODEL ANALYZES
   BudgetAnalyzer {
     df: [150 rows of budget items]
     
     Checks:
     ├─ check_duplicates()
     │  └─ Found 2: "Road X", "Bridge Y"
     │
     ├─ check_inflated_costs(ppra_rates)
     │  └─ Found 1: "Stationery" (5x PPRA)
     │
     └─ check_locations()
        └─ Found 0 issues
   }
                │
                ▼
   Returns: {
     "duplicates": [2 rows],
     "inflated": [1 row],
     "location_issues": []
   }

5. BRAIN REFINES
   summarize_results("Budget", results) {
     parts = []
     
     if duplicates > 0:
       parts.add("2 duplicates found")
     if inflated > 0:
       parts.add("1 inflated item found")
     
     return "Issues detected: 2 duplicates found, 1 inflated item found"
   }
                │
                ▼
   Optional LLM Enhancement (if available):
   
   llm.enhance_summary(
     "I found 2 projects listed twice in your budget:
      1. Road Construction X - $100k each (appears 2x)
      2. Bridge Construction Y - $250k each (appears 2x)
      
      Additionally, Stationery budget is $5,000 but PPRA 
      benchmark is only $1,000. This is 5x over budget.
      
      Recommendation: 
      • Consolidate duplicate projects
      • Review stationery allocation with finance"
   )

6. RESPONSE TO FRONTEND
   ┌─────────────────────────────────────────────────┐
   │ {                                               │
   │   "session_id": "session_abc123",               │
   │   "intent": "budget",                           │
   │   "response": {                                 │
   │     "summary": "2 duplicates found...",         │
   │     "raw": {...detailed results...}             │
   │   },                                            │
   │   "conversation_length": 1                      │
   │ }                                               │
   └─────────────────────────────────────────────────┘

7. FRONTEND DISPLAYS
   ┌──────────────────────────────────────────────────────┐
   │ 👤 You:                                              │
   │ "Any duplicate budget items?"                        │
   │                                                      │
   │ 🤖 Assistant:                                        │
   │ "I found 2 projects listed twice in your budget...   │
   │  [full natural language response]"                   │
   │                                                      │
   │ 🟦 Intent: Budget                                    │
   │                                                      │
   │ 📋 Detailed Analysis [▼ EXPAND]                      │
   │    {                                                 │
   │      "duplicates": [...],                            │
   │      "inflated": [...],                              │
   │      "location_issues": [...]                        │
   │    }                                                 │
   └──────────────────────────────────────────────────────┘

8. CONVERSATION CONTINUES
   User: "What about the stationery?"
   
   Context carries over:
   ├─ last_intent = "budget"
   ├─ history = [Turn 1, Turn 2]
   └─ session_id = "session_abc123"
   
   → Intent detected: "budget" (contextual)
   → Analysis continues in same domain
   → LLM has conversation history for context

═══════════════════════════════════════════════════════════════════
```

---

## Key Takeaways

### ✅ Your AI Architecture Works Like This:

1. **User Input Layer** (Streamlit)
   - Accepts natural language questions
   - Manages uploads
   - Displays responses

2. **Brain Layer** (SafariBrainAI)
   - Understands intent from keywords
   - Maintains conversation context
   - Routes to appropriate handler

3. **Model Layer** (Domain-Specific)
   - Budget, Procurement, Expense, Cross-Channel
   - Uses pre-trained logic & rules
   - Returns structured analysis

4. **LLM Layer** (Optional Enhancement)
   - Ollama (preferred, local, free)
   - OpenAI (optional, cloud, paid)
   - Fallback rules (always available)

5. **Response Layer**
   - Summarizes findings
   - Enhances with LLM (if available)
   - Returns human-friendly output

### ✅ The Flow is Automatic:

```
User types → Brain understands → Routes to model → Model analyzes → 
Brain refines → Optional LLM → Frontend displays → User sees answer
```

### ✅ Everything is Pre-Configured:

- ✓ Intent detection (keywords automatic)
- ✓ Model routing (logic-based)
- ✓ Data validation (checks built-in)
- ✓ LLM fallback (multi-layer)
- ✓ Session management (context preserved)

**You're all set! Just upload data and ask questions.** 🦁
