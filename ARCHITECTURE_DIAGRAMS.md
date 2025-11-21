# SAFARI AI Chatbot System - Visual Architecture

## High-Level System Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         END USERS                                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │  Streamlit   │  │  Web Browser │  │ Mobile App   │  │   CLI/API    │   │
│  │   UI         │  │   (Dashboard)│  │  (iOS/Droid) │  │  (curl)      │   │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘   │
└─────────┼──────────────────┼──────────────────┼──────────────────┼──────────┘
          │                  │                  │                  │
          │ HTTP/JSON        │ HTTP/JSON        │ HTTP/JSON        │ HTTP/JSON
          ▼                  ▼                  ▼                  ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    FastAPI Backend (Orchestrator)                           │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │ main.py                                                               │  │
│  │  • FastAPI app setup                                                 │  │
│  │  • CORS, middleware configuration                                    │  │
│  │  • Include all routers                                               │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │ routers/ai_router.py (API Endpoints)                                 │  │
│  │  ┌──────────────────────┐ ┌──────────────────────┐ ┌────────────┐  │  │
│  │  │ POST /ai/chat        │ │ GET /conversation/.. │ │ GET /ai/.. │  │  │
│  │  │ Main chatbot endpoint│ │ History retrieval    │ │ sample-data│  │  │
│  │  └──────────┬───────────┘ └──────────┬───────────┘ └──────┬─────┘  │  │
│  │             │                        │                   │        │  │
│  └─────────────┼────────────────────────┼───────────────────┼────────┘  │
└────────────────┼────────────────────────┼───────────────────┼────────────┘
                 │                        │                   │
                 ▼                        ▼                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                       SafariBrainAI (Agent/Brain)                           │
│  backend/brain/agent.py                                                    │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │ ConversationContext (Per-Session State)                             │  │
│  │  ├─ session_id: str                                                 │  │
│  │  ├─ history: List[Dict] # Full message history                      │  │
│  │  ├─ data_context: Dict # budget_df, tender_df, expense_df, rates    │  │
│  │  ├─ last_intent: str # For contextual queries                       │  │
│  │  └─ analysis_results: Dict # Cache                                  │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │ SafariBrainAI (Main Class)                                          │  │
│  │                                                                      │  │
│  │  ┌──────────────────────────────────────────────────────────────┐  │  │
│  │  │ chat(session_id, user_message, **data)                       │  │  │
│  │  │  1. Get or create session                                    │  │  │
│  │  │  2. Update data context                                      │  │  │
│  │  │  3. Add user message to history                              │  │  │
│  │  │  4. Detect intent                                            │  │  │
│  │  │  5. Route to handler                                         │  │  │
│  │  │  6. Add response to history                                  │  │  │
│  │  │  7. Return response with intent                              │  │  │
│  │  └──────────────────────────────────────────────────────────────┘  │  │
│  │                                                                      │  │
│  │  ┌──────────────────────────────────────────────────────────────┐  │  │
│  │  │ Intent Detection                                             │  │  │
│  │  │  • understand_intent(text, context)                          │  │  │
│  │  │    ├─ "budget" → budget                                      │  │  │
│  │  │    ├─ "tender/procurement" → procurement                     │  │  │
│  │  │    ├─ "expense/claim" → expense                              │  │  │
│  │  │    ├─ "cross/correlate" → cross                              │  │  │
│  │  │    └─ else + context.last_intent → contextual               │  │  │
│  │  └──────────────────────────────────────────────────────────────┘  │  │
│  │                                                                      │  │
│  │  ┌──────────────────────────────────────────────────────────────┐  │  │
│  │  │ Routing Handlers                                             │  │  │
│  │  │  • _handle_budget_query()     → BudgetAnalyzer              │  │  │
│  │  │  • _handle_procurement_query() → ProcurementAnalyzer        │  │  │
│  │  │  • _handle_expense_query()    → ExpenseAnalyzer             │  │  │
│  │  │  • _handle_cross_channel_query() → CrossChannelEngine       │  │  │
│  │  │  • _handle_general_query()    → Help text / LLM future      │  │  │
│  │  └──────────────────────────────────────────────────────────────┘  │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
         │                      │                    │                    │
         ▼                      ▼                    ▼                    ▼
┌──────────────────────┬──────────────────────┬──────────────────────┬──────────────┐
│ Domain Models        │                      │                      │              │
├──────────────────────┤                      │                      │              │
│ BudgetAnalyzer       │ ProcurementAnalyzer  │ ExpenseAnalyzer      │ CrossChannel │
├──────────────────────┤ ├──────────────────┤ ├──────────────────┤  │ Engine       │
│• detect_duplicate    │ │• detect_overpriced│ │• detect_duplicate │  │              │
│  _projects()         │ │  _bids()          │ │  _claims()        │  │ • correlate_ │
│• detect_inflated     │ │• detect_unqualif  │ │• validate_etims() │  │   budget_    │
│  _costs()            │ │  _ied_vendors()   │ │• per_diem_check() │  │   procure()  │
│• geolocation_check() │ │• detect_missing   │ │                   │  │ • detect_    │
│• run_all_checks()    │ │  _docs()          │ │ • run_all_checks()│  │   project_   │
└──────────────────────┤ │• run_all_checks() │ └──────────────────┘  │   mismatch() │
                       └──────────────────────┤                        │ • link_      │
                                              │                        │   travel_    │
                                              │                        │   to_tender()│
                                              │                        │ • compute_   │
                                              │                        │   risk_score│
                                              │                        │              │
                                              └──────────────────────┴──────────────┘
```

## Request-Response Flow Diagram

```
USER REQUEST
    │
    ├─ Message: "Analyze our budget"
    ├─ Session: "user_123"
    └─ Data: [budget CSV rows]
         │
         ▼
    ┌─────────────────────────────────┐
    │ POST /ai/chat                   │
    │ (FastAPI Endpoint)              │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │ brain.chat()                    │
    │ (SafariBrainAI)                 │
    └────────────┬────────────────────┘
                 │
         ┌───────┴────────┐
         ▼                ▼
    ┌─────────────┐  ┌──────────────────────┐
    │ Get Session │  │ Update Data Context  │
    └─────────────┘  └──────────────────────┘
         │                   │
         │                   ▼
         │            ┌──────────────────────┐
         │            │ Store budget_df      │
         │            │ in context           │
         │            └──────────────────────┘
         │
         ▼
    ┌─────────────────────────────────┐
    │ Store User Message in History   │
    │ {role: "user", content: "...",  │
    │  timestamp: "..."}              │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │ understand_intent("Analyze      │
    │ our budget")                    │
    │ → Intent: "budget"              │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │ Route to Handler:               │
    │ _handle_budget_query()          │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │ Call Domain Model:              │
    │ BudgetAnalyzer.run_all_checks() │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │ Analysis Results:               │
    │ • duplicates: Empty             │
    │ • inflated: Empty               │
    │ • invalid_locations: Empty      │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │ Generate Summary:               │
    │ "All Budget checks passed.      │
    │  No issues detected."           │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │ Store Assistant Response in     │
    │ History:                        │
    │ {role: "assistant",             │
    │  content: "All Budget checks...",
    │  timestamp: "..."}              │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │ Return ChatResponse             │
    │ {                               │
    │   session_id: "user_123",       │
    │   intent: "budget",             │
    │   summary: "All checks passed", │
    │   raw: {analysis details},      │
    │   conversation_length: 2        │
    │ }                               │
    └────────────┬────────────────────┘
                 │
                 ▼
    RESPONSE TO USER
```

## Session Management Lifecycle

```
┌─ Session Creation ─────────────────────────────────────┐
│                                                        │
│  1. First chat() call with session_id                  │
│     ↓                                                  │
│  2. get_or_create_session("user_123")                  │
│     ↓                                                  │
│  3. ConversationContext instantiated                   │
│     • Empty history []                                 │
│     • Empty data_context {}                            │
│     • last_intent = None                               │
│     ↓                                                  │
│  4. Stored in brain.conversations["user_123"]          │
│                                                        │
└────────────────────────────────────────────────────────┘

┌─ Session Usage (Multi-turn) ───────────────────────────┐
│                                                        │
│  Turn 1: chat("user_123", "Hello")                     │
│    • Read: context = conversations["user_123"]         │
│    • Update: data_context.budget_df = new_budget       │
│    • Store: history += [user_msg, assistant_response]  │
│    • Update: last_intent = "budget"                    │
│    • Return: response                                  │
│                                                        │
│  Turn 2: chat("user_123", "Check expenses")            │
│    • Read: context = conversations["user_123"]         │
│    • History available: [msg1, msg2, msg3, msg4]       │
│    • Intent detection: uses context.last_intent        │
│    • Store: history += [user_msg, assistant_response]  │
│    • Return: response                                  │
│                                                        │
│  Turn 3...N: Repeat                                    │
│                                                        │
└────────────────────────────────────────────────────────┘

┌─ Session Cleanup ──────────────────────────────────────┐
│                                                        │
│  Manual: POST /ai/clear-session/user_123              │
│    • brain.conversations.pop("user_123")               │
│    • All history deleted                               │
│                                                        │
│  Automatic (Future): Cron job or scheduler             │
│    • Check session age                                 │
│    • Delete if > TTL (e.g., 1 hour)                    │
│                                                        │
└────────────────────────────────────────────────────────┘
```

## Data Flow Example: Budget Analysis Query

```
START
  │
  └─▶ User: "Analyze our budget for issues"
       │
       ▼
    ┌─────────────────────────────────────┐
    │ Payload to /ai/chat                 │
    │ {                                   │
    │   session_id: "user_123",           │
    │   message: "Analyze our budget...", │
    │   budget: [{item, amount, ...}]     │
    │ }                                   │
    └────────────┬────────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────────┐
    │ 1. Load Session                     │
    │ ctx = get_or_create_session()       │
    └────────────┬────────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────────┐
    │ 2. Set Data Context                 │
    │ ctx.data_context = {                │
    │   budget_df: pd.DataFrame(budget),  │
    │   ppra_rates: defaults,             │
    │   geolocator: DummyGeolocator()     │
    │ }                                   │
    └────────────┬────────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────────┐
    │ 3. Detect Intent                    │
    │ "Analyze our budget" → budget       │
    └────────────┬────────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────────┐
    │ 4. Route to Handler                 │
    │ _handle_budget_query()              │
    └────────────┬────────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────────┐
    │ 5. Call Domain Model                │
    │ BudgetAnalyzer(budget_df)           │
    │ .run_all_checks(ppra_rates, geo)    │
    │                                     │
    │ Returns:                            │
    │ {                                   │
    │   duplicates: [],                   │
    │   inflated: [],                     │
    │   invalid_locations: []             │
    │ }                                   │
    └────────────┬────────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────────┐
    │ 6. Generate Summary                 │
    │ "All Budget checks passed.          │
    │  No issues detected."               │
    └────────────┬────────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────────┐
    │ 7. Store in History                 │
    │ User:      "Analyze our budget..." │
    │ Assistant: "All Budget checks..." │
    └────────────┬────────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────────┐
    │ 8. Return Response                  │
    │ {                                   │
    │   session_id: "user_123",           │
    │   intent: "budget",                 │
    │   summary: "All checks passed",     │
    │   raw: {analysis details},          │
    │   conversation_length: 2            │
    │ }                                   │
    └────────────┬────────────────────────┘
                 │
                 ▼
    Response to User (in Streamlit or API client)
                 │
                 ▼
    DISPLAY:
    "✓ Budget Analysis Complete
     All Budget checks passed. No issues detected."
     [View Details]

END
```

---

## Summary: How It All Fits Together

1. **User Interface** (Streamlit or HTTP Client)
   - Sends message + optional CSV data
   - Displays response in chat format

2. **API Layer** (FastAPI Router)
   - Receives request at `/ai/chat`
   - Validates input
   - Calls brain

3. **Brain** (SafariBrainAI)
   - Maintains session context
   - Detects intent
   - Routes to appropriate model

4. **Domain Models** (Budget, Procurement, Expense, Cross-Channel)
   - Performs analysis
   - Returns structured results

5. **Response** 
   - Formatted as ChatResponse
   - Stored in history
   - Sent back to user

**Result**: Seamless multi-turn conversation with intelligent routing and persistent context! 🎯
