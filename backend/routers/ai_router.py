# backend/routers/ai_router.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import pandas as pd
import os
from backend.brain.agent import SafariBrainAI

# -------------------------------
# Create router
# -------------------------------
router = APIRouter(
    prefix="/ai",
    tags=["AI Orchestrator"]
)

# -------------------------------
# Request/Response models
# -------------------------------
class AIRequest(BaseModel):
    """Legacy request model for backward compatibility."""
    instruction: str
    budget: Optional[List[dict]] = None
    tenders: Optional[List[dict]] = None
    expenses: Optional[List[dict]] = None


class ChatMessage(BaseModel):
    """Single chat message."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[str] = None


class ChatRequest(BaseModel):
    """Chat endpoint request (chatbot mode)."""
    session_id: str  # Unique conversation ID
    message: str  # User message
    budget: Optional[List[dict]] = None  # Optional data uploads
    tenders: Optional[List[dict]] = None
    expenses: Optional[List[dict]] = None


class ChatResponse(BaseModel):
    """Chat endpoint response."""
    session_id: str
    intent: str
    summary: str  # Main response text
    raw: Optional[dict] = None  # Analysis details
    conversation_length: int


class ConversationHistoryRequest(BaseModel):
    """Request to fetch conversation history."""
    session_id: str


# -------------------------------
# Instantiate Brain AI
# -------------------------------
brain = SafariBrainAI()


# Utility: load default PPRA rates
def load_ppra_rates():
    """Load PPRA rates from file or return defaults."""
    ppra_rates_path = os.path.join("data", "ppra_rates.csv")
    if os.path.exists(ppra_rates_path):
        return pd.read_csv(ppra_rates_path)
    return pd.DataFrame([
        {"item": "Stationery", "ppra_rate": 100},
        {"item": "Travel", "ppra_rate": 2000},
        {"item": "Equipment", "ppra_rate": 5000},
    ])


# Utility: load sample data
def load_sample_data():
    """Load sample CSVs from data folder."""
    data_dir = "data"
    budget_df = pd.DataFrame()
    tender_df = pd.DataFrame()
    expense_df = pd.DataFrame()
    
    budget_path = os.path.join(data_dir, "sample_budget.csv")
    if os.path.exists(budget_path):
        budget_df = pd.read_csv(budget_path)
    
    tender_path = os.path.join(data_dir, "sample_tenders.csv")
    if os.path.exists(tender_path):
        tender_df = pd.read_csv(tender_path)
    
    expense_path = os.path.join(data_dir, "sample_expenses.csv")
    if os.path.exists(expense_path):
        expense_df = pd.read_csv(expense_path)
    
    return budget_df, tender_df, expense_df


# ========== CHATBOT ENDPOINTS ==========

@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(req: ChatRequest):
    """
    Main chatbot endpoint: maintains conversation state and routes queries.
    
    Example request:
    {
        "session_id": "user_123",
        "message": "Analyze my budget",
        "budget": [{"item": "Project A", "amount": 1000, ...}]
    }
    """
    try:
        # Convert list data to DataFrames
        budget_df = pd.DataFrame(req.budget) if req.budget else None
        tender_df = pd.DataFrame(req.tenders) if req.tenders else None
        expense_df = pd.DataFrame(req.expenses) if req.expenses else None
        ppra_rates = load_ppra_rates()
        
        # Call chat method with context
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
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Chat error: {str(e)}")


@router.get("/conversation/{session_id}")
async def get_conversation_history(session_id: str):
    """Retrieve full conversation history for a session."""
    try:
        context = brain.get_or_create_session(session_id)
        return {
            "session_id": session_id,
            "history": context.history,
            "last_intent": context.last_intent,
            "message_count": len(context.history)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error retrieving history: {str(e)}")


@router.post("/clear-session/{session_id}")
async def clear_session(session_id: str):
    """Clear a conversation session."""
    if session_id in brain.conversations:
        del brain.conversations[session_id]
        return {"status": "success", "message": f"Session {session_id} cleared"}
    return {"status": "not_found", "message": f"Session {session_id} not found"}


# ========== LEGACY ENDPOINTS (backward compatibility) ==========

@router.post("/ask")
async def ask_ai(req: AIRequest):
    """
    Legacy endpoint for single-shot analysis.
    Use /chat endpoint for multi-turn conversations.
    """
    try:
        # Convert CSV uploads to DataFrames
        budget_df = pd.DataFrame(req.budget) if req.budget else pd.DataFrame()
        tender_df = pd.DataFrame(req.tenders) if req.tenders else pd.DataFrame()
        expense_df = pd.DataFrame(req.expenses) if req.expenses else pd.DataFrame()
        ppra_rates = load_ppra_rates()

        # Call hybrid brain AI
        result = brain.handle_request(
            text=req.instruction,
            budget_df=budget_df,
            tender_df=tender_df,
            expense_df=expense_df,
            ppra_rates=ppra_rates
        )

        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error: {str(e)}")


@router.get("/sample-data")
async def get_sample_data():
    """Load and return sample CSV data for testing."""
    try:
        budget_df, tender_df, expense_df = load_sample_data()
        return {
            "budget": budget_df.to_dict(orient="records") if not budget_df.empty else [],
            "tenders": tender_df.to_dict(orient="records") if not tender_df.empty else [],
            "expenses": expense_df.to_dict(orient="records") if not expense_df.empty else []
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error loading sample data: {str(e)}")
