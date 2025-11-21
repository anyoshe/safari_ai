# 🦁 SAFARI AI - Complete Workflow

## How Your AI Works (Step-by-Step)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      USER INPUT                                        │
│              "What budget issues do I have?"                           │
└──────────────────────────┬──────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    SAFARI BRAIN AI (Agent)                             │
│              backend/brain/agent.py - SafariBrainAI                    │
│                                                                        │
│  1. Receives user message                                             │
│  2. Maintains conversation context & history                          │
│  3. Analyzes intent of the query                                      │
└──────────────────────────┬──────────────────────────────────────────────┘
                           │
                ┌──────────┴──────────┐
                │  INTENT DETECTION  │
                └──────────┬──────────┘
                           │
        ┌──────────────────┼──────────────────┬───────────────────┬──────────────────┐
        │                  │                  │                   │                  │
        ▼                  ▼                  ▼                   ▼                  ▼
    BUDGET           PROCUREMENT          EXPENSE         CROSS-CHANNEL          GENERAL
    Intent            Intent               Intent            Intent              Intent
   Keywords:         Keywords:           Keywords:         Keywords:           (Default)
  "budget"          "tender"            "expense"         "cross"
  "cost"            "procurement"        "claim"          "compare"
  "inflate"         "bid"               "reimburse"       "correlate"
```

## ✅ Route 1: BUDGET QUERY
```
User Input: "Are there duplicate budget items?"
                │
                ▼
Intent Detection: "BUDGET"
                │
                ▼
┌─────────────────────────────────────────────────────────────┐
│  _handle_budget_query(user_message, context)               │
│                                                             │
│  1. Check if budget_df is loaded                           │
│  2. If NOT: Return "Please upload budget CSV"              │
│  3. If YES: Pass to BudgetAnalyzer model                   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  BudgetAnalyzer Model                                       │
│  backend/models/budget_model.py                             │
│                                                             │
│  Analyzes: budget_df using pre-trained logic               │
│  Checks:                                                    │
│  • Duplicate entries (same project multiple times)         │
│  • Inflated costs (exceeds PPRA benchmarks)                │
│  • Location issues (invalid/missing locations)             │
│  • Project mismatches                                      │
│                                                             │
│  Returns: {                                                 │
│    "duplicates": [rows...],                                │
│    "inflated": [rows...],                                  │
│    "location_issues": [rows...],                           │
│    ...                                                      │
│  }                                                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  Brain Refines Results                                      │
│  backend/brain/agent.py                                     │
│                                                             │
│  1. Takes raw model output                                 │
│  2. Summarizes: "5 duplicates found, 2 inflated items"    │
│  3. Enhanced by LLM (if available):                         │
│     - More natural language                                │
│     - Actionable recommendations                           │
│     - Risk assessment                                      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  RESPONSE TO USER                                           │
│                                                             │
│  "I found 5 duplicate budget entries and 2 items           │
│   exceeding PPRA rates. Here's what to investigate:        │
│   - Project X listed twice with different amounts          │
│   - Item Y cost 50% above benchmark                        │
│   Action: Review and consolidate duplicates."              │
│                                                             │
│  (With detailed breakdown in expandable section)           │
└─────────────────────────────────────────────────────────────┘
```

## ✅ Route 2: PROCUREMENT QUERY
```
User Input: "Check for overpriced tenders"
                │
                ▼
Intent Detection: "PROCUREMENT"
                │
                ▼
┌─────────────────────────────────────────────────────────────┐
│  _handle_procurement_query(user_message, context)          │
│                                                             │
│  1. Check if tender_df is loaded                           │
│  2. If NOT: Return "Please upload tender CSV"              │
│  3. If YES: Pass to ProcurementAnalyzer model              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  ProcurementAnalyzer Model                                  │
│  backend/models/procurement_model.py                        │
│                                                             │
│  Analyzes: tender_df using pre-trained logic               │
│  Checks:                                                    │
│  • Overpriced bids (exceeds fair market value)             │
│  • Vendor compliance (tax status, documentation)           │
│  • Missing documents (required paperwork)                  │
│  • Geolocation mismatches                                  │
│                                                             │
│  Returns: {                                                 │
│    "overpriced": [bids...],                                │
│    "non_compliant": [vendors...],                          │
│    "missing_docs": [tenders...],                           │
│    ...                                                      │
│  }                                                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  Brain Refines Results                                      │
│                                                             │
│  1. Takes raw model output                                 │
│  2. Summarizes findings                                    │
│  3. Enhanced by LLM:                                        │
│     - Vendor reputation scoring                            │
│     - Risk alerts                                          │
│     - Procurement recommendations                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  RESPONSE TO USER                                           │
│                                                             │
│  "Tender analysis found 3 overpriced bids and              │
│   1 non-compliant vendor. Details:                         │
│   - Vendor A: 45% above market rate                        │
│   - Vendor B: Missing tax certificate                      │
│   Recommendation: Renegotiate with Vendor A,               │
│   request documents from Vendor B"                         │
└─────────────────────────────────────────────────────────────┘
```

## ✅ Route 3: EXPENSE QUERY
```
User Input: "Audit my expenses"
                │
                ▼
Intent Detection: "EXPENSE"
                │
                ▼
┌─────────────────────────────────────────────────────────────┐
│  _handle_expense_query(user_message, context)              │
│                                                             │
│  1. Check if expense_df is loaded                          │
│  2. If NOT: Return "Please upload expense CSV"             │
│  3. If YES: Pass to ExpenseAnalyzer model                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  ExpenseAnalyzer Model                                      │
│  backend/models/expense_model.py                            │
│                                                             │
│  Analyzes: expense_df using pre-trained logic              │
│  Checks:                                                    │
│  • Duplicate claims (same expense claimed multiple times)  │
│  • ETIMS violations (invalid invoice numbers)              │
│  • Per-diem violations (exceeds daily limits by location)  │
│  • Staff cost anomalies                                    │
│                                                             │
│  Returns: {                                                 │
│    "duplicate_claims": [expenses...],                      │
│    "etims_invalid": [invoices...],                         │
│    "over_claims": [per-diem violations...],                │
│    ...                                                      │
│  }                                                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  Brain Refines Results                                      │
│                                                             │
│  1. Takes raw model output                                 │
│  2. Summarizes findings with amounts                       │
│  3. Enhanced by LLM:                                        │
│     - Impact assessment                                    │
│     - Recovery recommendations                             │
│     - Policy guidance                                      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  RESPONSE TO USER                                           │
│                                                             │
│  "Expense audit found 2 duplicate claims totaling          │
│   $5,000 and 3 per-diem violations. Details:               │
│   - Staff X claimed travel twice on same date              │
│   - Location Y daily limit exceeded by 120%                │
│   Recovery potential: $7,500                               │
│   Action: Flag for HR review"                              │
└─────────────────────────────────────────────────────────────┘
```

## ✅ Route 4: CROSS-CHANNEL QUERY
```
User Input: "Cross-check all my data"
                │
                ▼
Intent Detection: "CROSS-CHANNEL"
                │
                ▼
┌─────────────────────────────────────────────────────────────┐
│  _handle_cross_channel_query(user_message, context)        │
│                                                             │
│  1. Check if ALL three datasets loaded:                    │
│     - budget_df, tender_df, expense_df                     │
│  2. If ANY missing: Return "Upload all 3 files"            │
│  3. If ALL present: Pass to CrossChannelEngine              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  CrossChannelEngine Model                                   │
│  backend/models/risk_engine.py                              │
│                                                             │
│  Correlates ALL three datasets:                             │
│                                                             │
│  1. Budget ↔ Procurement:                                  │
│     - Check if tenders match budgeted amounts              │
│     - Identify over/under-budget items                     │
│     - Flag project mismatches                              │
│                                                             │
│  2. Procurement ↔ Expense:                                 │
│     - Link tender deliverables to travel expenses          │
│     - Identify suspicious patterns                         │
│     - Check staff involvement consistency                  │
│                                                             │
│  3. Budget ↔ Expense:                                      │
│     - Verify expenses stay within budget                   │
│     - Identify duplicate effort                            │
│     - Overall project health                               │
│                                                             │
│  Returns: {                                                 │
│    "budget_tender_mismatches": [correlations...],          │
│    "suspicious_patterns": [patterns...],                   │
│    "risk_score": 0.75,                                     │
│    ...                                                      │
│  }                                                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  Brain Synthesizes Cross-Channel Insights                   │
│                                                             │
│  1. Combines findings from all 3 models                    │
│  2. Identifies system-wide risks                           │
│  3. Enhanced by LLM:                                        │
│     - Cross-system recommendations                         │
│     - Holistic risk assessment                             │
│     - Compliance guidance                                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  RESPONSE TO USER                                           │
│                                                             │
│  "Cross-channel analysis reveals:                          │
│   • 5 budget-tender mismatches (budget vs actual spend)    │
│   • 2 suspicious patterns (same staff on unrelated items)  │
│   • Overall Risk Score: 7.5/10 (MEDIUM-HIGH)              │
│                                                             │
│   Priority Actions:                                        │
│   1. Review budget vs tender alignment                     │
│   2. Investigate staff overlap anomalies                   │
│   3. Audit high-risk expense categories"                   │
└─────────────────────────────────────────────────────────────┘
```

## ✅ Route 5: GENERAL QUERY (LLM)
```
User Input: "What is budgeting?"
                │
                ▼
Intent Detection: "GENERAL"
                │
                ▼
┌─────────────────────────────────────────────────────────────┐
│  _handle_general_query(user_message, context)              │
│                                                             │
│  1. This is NOT a domain-specific question                 │
│  2. Route to LLM provider                                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  LLM Provider (backend/utils/llm_provider.py)              │
│                                                             │
│  1. Check LLM availability (auto-detect):                  │
│     - Try Ollama first (free, local, recommended)          │
│     - Fall back to OpenAI if API key available             │
│     - Fall back to rule-based if neither available         │
│                                                             │
│  2. Send to LLM with:                                      │
│     - System prompt: "You are SAFARI AI financial expert"  │
│     - Conversation history (last 10 turns)                 │
│     - User message                                         │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
    OLLAMA         OPENAI        FALLBACK
  (Preferred)     (Backup)      (Rule-based)
        │              │              │
        └──────────────┼──────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  RESPONSE TO USER                                           │
│                                                             │
│  "Budgeting is the process of planning and allocating      │
│   financial resources. In government, it ensures:          │
│   • Accountability and transparency                        │
│   • Efficient resource use                                 │
│   • Prevention of fraud and waste                          │
│   • Alignment with strategic goals                         │
│                                                             │
│   In SAFARI AI context, I help you:                        │
│   1. Detect budget anomalies (duplicates, inflation)       │
│   2. Compare budgets with actual spending                  │
│   3. Identify compliance violations"                       │
└─────────────────────────────────────────────────────────────┘
```

---

## Architecture Overview

```
┌──────────────────────────────────────────────────────────────────┐
│                     FRONTEND (Streamlit)                         │
│                   http://localhost:8501                          │
│                                                                  │
│  - Main App: frontend/app.py                                    │
│  - AI Chatbot: frontend/pages/5_AI_Chatbot.py                   │
│  - Other pages: Budget, Procurement, Expense, Cross-Channel     │
└──────────────────────┬───────────────────────────────────────────┘
                       │
                       │ HTTP/WebSocket
                       │
┌──────────────────────▼───────────────────────────────────────────┐
│                     BACKEND (FastAPI)                            │
│                   http://localhost:8000                          │
│                                                                  │
│  backend/main.py                                                 │
│  ├─ backend/routers/ai_router.py ──────────────┐               │
│  │  POST /ai/chat                              │               │
│  │                                              │               │
│  └─> SAFARI BRAIN (agent.py) ◄─────────────────┘               │
│      │                                                           │
│      ├─ budget_model.py (BudgetAnalyzer)                       │
│      ├─ procurement_model.py (ProcurementAnalyzer)             │
│      ├─ expense_model.py (ExpenseAnalyzer)                     │
│      ├─ risk_engine.py (CrossChannelEngine)                    │
│      └─ llm_provider.py (Ollama/OpenAI integration)            │
│                                                                  │
│  Utilities:                                                      │
│  ├─ etims_validation.py                                         │
│  ├─ geolocation.py                                              │
│  └─ ppra_validation.py                                          │
└──────────────────────────────────────────────────────────────────┘
                       │
                       │ Ollama HTTP API / OpenAI REST API
                       │
        ┌──────────────┴──────────────┐
        │                             │
        ▼                             ▼
    OLLAMA              OpenAI (GPT-3.5/GPT-4)
  http://localhost:11434    api.openai.com
  (Local, Free)         (Cloud, Paid - Optional)
```

---

## Data Flow Diagram

```
USER INPUT
    │
    ▼
FRONTEND (app.py or 5_AI_Chatbot.py)
    │
    ├─ Display chat interface
    ├─ Accept user message
    ├─ Display file uploaders
    │
    ▼
STREAMLIT SESSION STATE
    │
    ├─ session_id (unique conversation ID)
    ├─ chat_history (all messages)
    ├─ budget_df (uploaded CSV)
    ├─ tender_df (uploaded CSV)
    ├─ expense_df (uploaded CSV)
    │
    ▼
BACKEND API CALL (if using 0_Ask_SAFARI_AI.py)
OR DIRECT IMPORT (if using 5_AI_Chatbot.py)
    │
    ▼
SAFARI BRAIN AI (SafariBrainAI.chat())
    │
    ├─ Session management (ConversationContext)
    ├─ Intent detection (understand_intent)
    ├─ Data context management
    │
    ├─ ROUTE BY INTENT:
    │
    ├─ BUDGET → BudgetAnalyzer.run_all_checks()
    │           ├─ Check duplicates
    │           ├─ Check inflation (vs PPRA rates)
    │           ├─ Check locations
    │           └─ Return raw results
    │
    ├─ PROCUREMENT → ProcurementAnalyzer.run_all_checks()
    │                ├─ Check overpriced bids
    │                ├─ Check vendor compliance
    │                ├─ Check missing docs
    │                └─ Return raw results
    │
    ├─ EXPENSE → ExpenseAnalyzer.run_all_checks()
    │            ├─ Check duplicates
    │            ├─ Check ETIMS validation
    │            ├─ Check per-diem violations
    │            └─ Return raw results
    │
    ├─ CROSS → CrossChannelEngine methods
    │          ├─ correlate_budget_procurement()
    │          ├─ detect_project_mismatch()
    │          ├─ link_travel_to_tender()
    │          └─ Return correlated results
    │
    ├─ GENERAL → LLM Provider
    │            ├─ Check Ollama availability
    │            ├─ Check OpenAI API key
    │            ├─ Use fallback rules if neither available
    │            └─ Generate natural language response
    │
    ▼
BRAIN REFINES RESULTS
    │
    ├─ Summarize findings
    ├─ Add actionable insights
    ├─ Format for display
    │
    ▼
RESPONSE OBJECT
    │
    {
      "session_id": "xxx",
      "intent": "budget",
      "response": {
        "summary": "5 duplicates found...",
        "raw": {...detailed results...}
      },
      "conversation_length": 5
    }
    │
    ▼
FRONTEND DISPLAY
    │
    ├─ Show response text
    ├─ Show intent badge
    ├─ Show expandable raw analysis
    ├─ Add to chat history
    │
    ▼
USER SEES ANSWER
```

---

## LLM Integration Flow

```
General Query: "What is budgeting?"
    │
    ▼
SafariBrainAI._handle_general_query()
    │
    ▼
get_llm() ──────────────────┐
                            │
                    ┌───────▼────────┐
                    │ LLMProvider    │
                    │ initialized?   │
                    └───────┬────────┘
                            │
              ┌─────────────┼─────────────┐
              │             │             │
              ▼             ▼             ▼
        ┌─────────┐   ┌────────────┐ ┌──────────┐
        │ OLLAMA  │   │  OPENAI    │ │ FALLBACK │
        │ Running?│   │ API Key?   │ │ Rules    │
        │ ✓ Yes   │   │ ✓ Yes (opt)│ │ ✓ Always │
        └────┬────┘   └────┬───────┘ └────┬─────┘
             │             │              │
             ├─────────────┼──────────────┤
             ▼             ▼              ▼
    Ollama Success   OpenAI Success  Fallback Response
    (Preferred)      (Backup)        (Rule-based)
             │             │              │
             └─────────────┼──────────────┘
                           │
                           ▼
                    Response to User

EXECUTION ORDER (Auto-detect):
1. Try Ollama → Success: Use Ollama, Stop
2. Try OpenAI → Success: Use OpenAI, Stop
3. Fallback → Always: Use Rule-based Response
```

---

## Session Management

```
Session Creation:
    User starts chat
         │
         ▼
    SafariBrainAI.get_or_create_session(session_id)
         │
         ├─ ConversationContext object created
         ├─ Contains:
         │  ├─ session_id (unique ID)
         │  ├─ history (all messages)
         │  ├─ data_context (budget_df, tender_df, etc)
         │  └─ last_intent (for contextual follow-ups)
         │
         ▼
    Stored in: SafariBrainAI.conversations[session_id]
    Persists across messages in SAME SESSION

Multi-turn Conversation:
    Turn 1: "Analyze budget"      → Intent: budget
            Brain receives context → Analyzes
            Response added to history

    Turn 2: "Check that again"    → Intent detection sees "that"
            + last_intent = "budget"
            → Uses contextual intent: budget
            + History available for LLM context

    Turn 3: "Cross-check it"      → Similar contextual resolution
            + History helps LLM understand "it"
```

---

## Summary: The Complete Flow

```
1. USER ASKS QUESTION
   └─ "What budget issues do I have?"

2. BRAIN RECEIVES MESSAGE
   └─ SafariBrainAI.chat(session_id, user_message, uploaded_files)

3. BRAIN DETECTS INTENT
   └─ analyze_intent() → "budget"

4. BRAIN CHECKS DATA
   └─ Is budget_df loaded? YES → Proceed

5. BRAIN ROUTES TO MODEL
   └─ BudgetAnalyzer.run_all_checks()

6. MODEL ANALYZES
   └─ Compares data against logic & rules
   └─ Returns: {duplicates, inflated, location_issues, ...}

7. BRAIN REFINES
   └─ Summarize: "5 duplicates, 2 inflated items"
   └─ Optional LLM enhancement with recommendations

8. RESPONSE SENT TO FRONTEND
   └─ Assistant message added to chat history
   └─ Displayed with intent badge & expandable details

9. USER SEES ANSWER
   └─ Natural language summary
   └─ Actionable insights
   └─ Detailed raw analysis available

10. CONVERSATION CONTINUES
    └─ Follow-up questions use session history
    └─ Context maintained across turns
```

---

## Configuration

**Environment Variables (.env):**
```
LLM_PROVIDER=ollama           # "ollama", "openai", or "auto"
OLLAMA_API_URL=http://localhost:11434
OPENAI_API_KEY=sk-...         # Optional, for paid OpenAI
```

**Models Used:**
- **Ollama** (Recommended): Mistral (free, local, fast)
- **OpenAI** (Optional): GPT-3.5-turbo or GPT-4 (paid, powerful)
- **Fallback** (Always): Rule-based responses (no cost, basic)

---

## Testing the Flow

1. **Test Budget Analysis:**
   ```
   User: "Find budget duplicates"
   → Intent: budget
   → Model: BudgetAnalyzer
   → Response: List of duplicates with details
   ```

2. **Test LLM:**
   ```
   User: "What is cost control?"
   → Intent: general
   → Model: None (use LLM)
   → Response: Educational answer from Ollama/OpenAI
   ```

3. **Test Context:**
   ```
   Turn 1: "Analyze budget" → Intent: budget
   Turn 2: "Check that data" → Intent: budget (contextual)
   Turn 3: "Show all issues" → Intent: budget (contextual)
   ```

---

✅ **Your AI is now fully documented and operational!**
