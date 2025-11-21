# 🦁 SAFARI AI - Intent Detection & Routing Guide

## How Intent Detection Works

```python
def understand_intent(text: str) -> str:
    text = text.lower()
    
    # BUDGET INTENT
    if "budget" in text or "cost" in text or "inflate" in text:
        return "budget"
    
    # PROCUREMENT INTENT
    elif "tender" in text or "procurement" in text or "bid" in text:
        return "procurement"
    
    # EXPENSE INTENT
    elif "expense" in text or "claim" in text or "reimburse" in text:
        return "expense"
    
    # CROSS-CHANNEL INTENT
    elif "cross" in text or "correlate" in text or "compare" in text:
        return "cross"
    
    # GENERAL/LLM INTENT (DEFAULT)
    else:
        return "general"
```

---

## Intent Detection Keywords

### 🟦 BUDGET INTENT
**Keywords:** budget, cost, inflate, duplicate, anomal, allocation, spending, plan

**Examples:**
- ✅ "Analyze budget"
- ✅ "Are there duplicate budget items?"
- ✅ "Check for inflated costs"
- ✅ "What budget issues exist?"

**What Happens:**
1. Budget CSV uploaded
2. BudgetAnalyzer checks for:
   - Duplicate projects (same item listed twice)
   - Inflated items (cost > PPRA benchmark)
   - Location issues (invalid/missing)
3. Returns specific findings
4. Brain summarizes for user

---

### 🟩 PROCUREMENT INTENT
**Keywords:** tender, procurement, bid, vendor, supplier, contract, purchase

**Examples:**
- ✅ "Check tenders"
- ✅ "Find overpriced bids"
- ✅ "Review vendor compliance"
- ✅ "What procurement issues?"

**What Happens:**
1. Tender CSV uploaded
2. ProcurementAnalyzer checks for:
   - Overpriced bids (> fair market value)
   - Vendor compliance (tax status, docs)
   - Missing documents
   - Geolocation mismatches
3. Returns specific findings
4. Brain summarizes for user

---

### 🟨 EXPENSE INTENT
**Keywords:** expense, claim, reimburse, travel, staff, cost, reimbursement

**Examples:**
- ✅ "Audit expenses"
- ✅ "Find duplicate claims"
- ✅ "Check per-diem violations"
- ✅ "Review expense anomalies"

**What Happens:**
1. Expense CSV uploaded
2. ExpenseAnalyzer checks for:
   - Duplicate claims (same expense twice)
   - ETIMS violations (invalid invoices)
   - Per-diem violations (over daily limit)
   - Staff anomalies
3. Returns specific findings
4. Brain summarizes for user

---

### 🟪 CROSS-CHANNEL INTENT
**Keywords:** cross, correlate, compare, all, overall, align, mismatch

**Examples:**
- ✅ "Cross-check all data"
- ✅ "Correlate budget and procurement"
- ✅ "Compare all datasets"
- ✅ "Find system-wide issues"

**What Happens:**
1. ALL three CSVs uploaded (budget, tender, expense)
2. CrossChannelEngine correlates:
   - Budget ↔ Procurement (do bids match budget?)
   - Procurement ↔ Expense (are expenses justified by tenders?)
   - Budget ↔ Expense (overall spending within budget?)
3. Identifies cross-system mismatches
4. Brain synthesizes holistic findings

---

### ⚪ GENERAL INTENT (LLM)
**Keywords:** What, Why, How, Define, Explain, Help, Tell me about

**Examples:**
- ✅ "What is budgeting?"
- ✅ "Why is compliance important?"
- ✅ "How do I prevent fraud?"
- ✅ "Tell me about PPRA"
- ✅ "Help me understand this"

**What Happens:**
1. Intent detected as "general"
2. Query sent to LLM (Ollama preferred)
3. LLM generates natural language response
4. Response includes context about SAFARI AI capabilities
5. User gets educational/explanatory answer

---

## Model Routing Decision Tree

```
User Input: "..."
    │
    ▼
SafariBrainAI.chat()
    │
    ├─ Parse message for intent keywords
    │
    ├─ Intent = "budget"?
    │  ├─ YES: Is budget_df loaded?
    │  │      ├─ YES → BudgetAnalyzer.run_all_checks()
    │  │      └─ NO  → "Please upload budget CSV"
    │  │
    │  ├─ Intent = "procurement"?
    │  ├─ YES: Is tender_df loaded?
    │  │      ├─ YES → ProcurementAnalyzer.run_all_checks()
    │  │      └─ NO  → "Please upload tender CSV"
    │  │
    │  ├─ Intent = "expense"?
    │  ├─ YES: Is expense_df loaded?
    │  │      ├─ YES → ExpenseAnalyzer.run_all_checks()
    │  │      └─ NO  → "Please upload expense CSV"
    │  │
    │  ├─ Intent = "cross"?
    │  ├─ YES: Are ALL three CSVs loaded?
    │  │      ├─ YES → CrossChannelEngine.correlate()
    │  │      └─ NO  → "Please upload all three CSVs"
    │  │
    │  └─ Intent = "general"?
    │     └─ YES → LLMProvider.generate_response()
    │              ├─ Try Ollama
    │              ├─ Try OpenAI
    │              └─ Use Fallback Rules
    │
    ▼
Generate Response
    │
    ├─ Add to chat history
    ├─ Return to frontend
    └─ Display to user
```

---

## Response Generation

### For Domain-Specific Queries (Budget/Procurement/Expense/Cross)

```
Raw Analysis Results
        │
        ▼
    Brain Summarization
        │
        ├─ Count issues found
        ├─ Format for readability
        ├─ Add severity levels
        │
        ▼
    Optional LLM Enhancement
        │
        ├─ Add recommendations
        ├─ Explain implications
        ├─ Provide action items
        │
        ▼
    Final Response
        │
        "I found X issues:
         • Issue 1: Description and impact
         • Issue 2: Description and impact
         Recommendations:
         - Action 1
         - Action 2"
```

### For General Queries (LLM)

```
LLM System Prompt
        │
    + Conversation History
        │
    + User Question
        │
        ▼
    LLM (Ollama/OpenAI)
        │
        ▼
    Generated Response
        │
    "You asked about budgeting...
     [Natural language explanation]
     In SAFARI AI context, I can help you...
     [Capabilities overview]"
```

---

## Complete Request Example

### Scenario: Budget Analysis Request

```
STEP 1: User Input
────────────────────────────────────────────────
Frontend: "Are there duplicate budget items?"

STEP 2: Session Retrieval
────────────────────────────────────────────────
session_id = "session_12345"
context = ConversationContext(session_id)

STEP 3: Intent Detection
────────────────────────────────────────────────
text = "are there duplicate budget items?"
if "budget" in text:
    intent = "budget"  ✓

STEP 4: Data Check
────────────────────────────────────────────────
if context.data_context["budget_df"] is not None:
    proceed = True  ✓

STEP 5: Model Routing
────────────────────────────────────────────────
if intent == "budget":
    result = _handle_budget_query(user_message, context)

STEP 6: Budget Analysis
────────────────────────────────────────────────
analyzer = BudgetAnalyzer(budget_df)
results = analyzer.run_all_checks(ppra_rates, geolocator)
{
  "duplicates": [
    {"project": "Road X", "amount": 100000, "count": 2},
    {"project": "Bridge Y", "amount": 250000, "count": 2}
  ],
  "inflated": [
    {"item": "Stationery", "budget": 5000, "ppra_rate": 1000}
  ],
  "location_issues": [...]
}

STEP 7: Summarization
────────────────────────────────────────────────
summary = "2 duplicate projects and 1 inflated item detected"

STEP 8: Optional LLM Enhancement
────────────────────────────────────────────────
enhanced = llm.enhance_summary_with_insights(results)
"I found 2 projects listed twice (Road X and Bridge Y),
 totaling $350,000 in potential duplicates. Additionally,
 stationery budget exceeds PPRA rate by 5x. 
 Recommendation: Consolidate duplicates and review 
 stationery allocation."

STEP 9: Response Object
────────────────────────────────────────────────
{
  "session_id": "session_12345",
  "intent": "budget",
  "response": {
    "summary": "2 duplicate projects and 1 inflated item",
    "raw": {...full analysis...}
  },
  "conversation_length": 1
}

STEP 10: Frontend Display
────────────────────────────────────────────────
✓ Chat message: "2 duplicate projects and 1 inflated item"
✓ Intent badge: "🟦 Budget"
✓ Expandable: Detailed breakdown available
✓ Chat history: Message saved

STEP 11: User Sees Response
────────────────────────────────────────────────
"I found 2 duplicate projects and 1 inflated item detected.
 
 Duplicates:
 • Road X - $100,000 (listed 2x)
 • Bridge Y - $250,000 (listed 2x)
 
 Inflated Items:
 • Stationery - Budget: $5,000 vs PPRA: $1,000
 
 Action Items:
 1. Consolidate duplicate entries
 2. Review stationery budget allocation
 3. Verify with finance team"
```

---

## Testing Different Intents

### Test Budget:
```bash
$ curl -X POST http://localhost:8000/ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Check for budget duplicates",
    "session_id": "test_1"
  }'

Expected: Intent = "budget"
```

### Test Procurement:
```bash
$ curl -X POST http://localhost:8000/ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Find overpriced tenders",
    "session_id": "test_2"
  }'

Expected: Intent = "procurement"
```

### Test General (LLM):
```bash
$ curl -X POST http://localhost:8000/ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is financial compliance?",
    "session_id": "test_3"
  }'

Expected: Intent = "general"
Response from Ollama/OpenAI
```

---

## Contextual Intent Resolution

### Multi-Turn Context Example:

```
TURN 1:
User: "Analyze the budget"
Intent: budget  ✓

TURN 2:
User: "Check that data again"
Intent Detection:
  - No explicit budget keyword
  - But last_intent = "budget"
  - Pronouns: "that", "again"
  - Contextual resolution: intent = "budget"  ✓

TURN 3:
User: "Show me all issues in it"
Intent Detection:
  - Vague language: "it", "all"
  - Conversation history available
  - Last analysis was budget
  - Contextual resolution: intent = "budget"  ✓
```

---

## Key Points

✅ **Intent Detection is Automatic** - Just type naturally!
✅ **Models are Pre-trained** - No configuration needed
✅ **LLM Falls Back Gracefully** - Works with or without Ollama/OpenAI
✅ **Context is Maintained** - Multi-turn conversations understood
✅ **Data is Optional** - Can answer general questions without CSVs
✅ **Responses are Refined** - Raw analysis + LLM enhancement + human-friendly output

---

## Troubleshooting

**Q: I asked about budget but got no analysis?**
A: You need to upload a budget CSV first. The brain checks for data availability.

**Q: General question not answered well?**
A: Install Ollama or configure OpenAI API key for better responses.

**Q: Intent detected wrong?**
A: Use clearer keywords or upload the relevant CSV to trigger intent.

**Q: How do I know which intent was detected?**
A: Check the chat interface - there's an intent badge showing the detected intent.
