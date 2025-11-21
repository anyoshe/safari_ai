# import re
# from backend.models.budget_model import BudgetAnalyzer
# from backend.models.procurement_model import ProcurementAnalyzer
# from backend.models.expense_model import ExpenseAnalyzer
# from backend.models.risk_engine import CrossChannelEngine

# class SafariBrainAI:

#     def understand_intent(self, text: str):
#         text = text.lower()

#         if "budget" in text:
#             return "budget"
#         if "tender" in text or "procurement" in text:
#             return "procurement"
#         if "expense" in text or "claim" in text:
#             return "expense"
#         if "cross" in text or "correlate" in text:
#             return "cross"
#         return "unknown"

#     def run_budget_analysis(self, budget_df, ppra_rates, geolocator):
#         model = BudgetAnalyzer(budget_df)
#         results = model.run_all_checks(ppra_rates, geolocator)

#         return {
#             "summary": self.summarize_results("Budget", results),
#             "raw": results
#         }

#     def run_procurement_analysis(self, tender_df, ppra_rates):
#         model = ProcurementAnalyzer(tender_df)
#         results = model.run_all_checks(ppra_rates)

#         return {
#             "summary": self.summarize_results("Procurement", results),
#             "raw": results
#         }

#     def run_expense_analysis(self, exp_df, etims_api, src_rates):
#         model = ExpenseAnalyzer(exp_df)
#         results = model.run_all_checks(etims_api, src_rates)

#         return {
#             "summary": self.summarize_results("Expenses", results),
#             "raw": results
#         }

#     def run_cross_analysis(self, bdf, tdf, edf):
#         engine = CrossChannelEngine()
        
#         merged = engine.correlate_budget_procurement(bdf, tdf)
#         mismatch = engine.detect_project_mismatch(merged)
#         travel = engine.link_travel_to_tender(tdf, edf)

#         return {
#             "summary": self.summarize_cross(mismatch, travel),
#             "raw": {
#                 "budget_vs_procurement": mismatch.to_dict(orient="records"),
#                 "tender_vs_expense": travel.to_dict(orient="records")
#             }
#         }

#     def summarize_results(self, label, results):
#         parts = []
#         for key, df in results.items():
#             count = len(df)
#             if count > 0:
#                 parts.append(f"{count} {key.replace('_', ' ')} found")
#         if not parts:
#             return f"All {label} checks passed. No issues detected."
#         return f"Issues detected: " + ", ".join(parts)

#     def summarize_cross(self, mismatch, travel):
#         msg = []
#         if len(mismatch) > 0:
#             msg.append(f"{len(mismatch)} budget-tender mismatches")
#         if len(travel) > 0:
#             msg.append(f"{len(travel)} suspicious tender-travel claims")

#         return " | ".join(msg) if msg else "Cross-channel analysis shows no anomalies."

import pandas as pd
from datetime import datetime
from typing import Optional, List, Dict, Any
from backend.models.budget_model import BudgetAnalyzer
from backend.models.procurement_model import ProcurementAnalyzer
from backend.models.expense_model import ExpenseAnalyzer
from backend.models.risk_engine import CrossChannelEngine
from backend.utils.llm_provider import get_llm


class ConversationContext:
    """Manages conversation history and context for multi-turn dialogue."""
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.history: List[Dict[str, str]] = []
        self.data_context = {
            "budget_df": None,
            "tender_df": None,
            "expense_df": None,
            "ppra_rates": None,
            "geolocator": None,
            "src_rates": None,
            "etims_api": None
        }
        self.last_intent = None
        self.analysis_results = {}
    
    def add_message(self, role: str, content: str):
        """Add a message to conversation history."""
        self.history.append({
            "role": role,  # "user" or "assistant"
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
    
    def set_data_context(self, **kwargs):
        """Update data context (dataframes, rates, APIs)."""
        for key, value in kwargs.items():
            if key in self.data_context:
                self.data_context[key] = value
    
    def get_conversation_summary(self, max_turns: int = 5) -> str:
        """Get a summary of recent conversation for context."""
        recent = self.history[-max_turns:] if len(self.history) > max_turns else self.history
        summary = "\n".join([f"{msg['role'].upper()}: {msg['content'][:100]}..." for msg in recent])
        return summary


class SafariBrainAI:
    """
    AI Brain that maintains conversation context and intelligently routes queries
    to domain-specific models (budget, procurement, expense, cross-channel analysis).
    """

    def __init__(self):
        self.conversations: Dict[str, ConversationContext] = {}

    def get_or_create_session(self, session_id: str) -> ConversationContext:
        """Retrieve or create a conversation session."""
        if session_id not in self.conversations:
            self.conversations[session_id] = ConversationContext(session_id)
        return self.conversations[session_id]

    def understand_intent(self, text: str, context: Optional[ConversationContext] = None) -> str:
        """
        Detect intent from the text with support for multi-turn context.
        Also considers previous intents and data loaded in session.
        """
        text_lower = text.lower()

        # Strong intent signals
        if any(word in text_lower for word in ["budget", "budgeting", "budget analysis"]):
            return "budget"
        if any(word in text_lower for word in ["tender", "procurement", "bid", "vendor"]):
            return "procurement"
        if any(word in text_lower for word in ["expense", "claim", "reimburs", "staff cost"]):
            return "expense"
        if any(word in text_lower for word in ["cross", "correlate", "compare", "all channels"]):
            return "cross"
        
        # Contextual intent: if user says "analyze that", refer to last intent
        if context and any(word in text_lower for word in ["analyze", "check", "review", "that", "it"]):
            if context.last_intent:
                return context.last_intent
        
        # Default to general query
        return "general"

    def chat(self, session_id: str, user_message: str, **data_context) -> Dict[str, Any]:
        """
        Main chat endpoint: maintains conversation state and routes to appropriate models.
        
        Args:
            session_id: Unique conversation identifier
            user_message: User's query
            **data_context: Optional budget_df, tender_df, expense_df, ppra_rates, etc.
        
        Returns:
            Dict with assistant response and analysis results
        """
        context = self.get_or_create_session(session_id)
        
        # Update data context if provided
        if data_context:
            context.set_data_context(**data_context)
        
        # Add user message to history
        context.add_message("user", user_message)
        
        # Determine intent
        intent = self.understand_intent(user_message, context)
        context.last_intent = intent
        
        # Route to appropriate handler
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
        
        # Add assistant response to history
        context.add_message("assistant", response.get("summary", ""))
        
        return {
            "session_id": session_id,
            "intent": intent,
            "response": response,
            "conversation_length": len(context.history)
        }

    def _handle_budget_query(self, user_message: str, context: ConversationContext) -> Dict[str, Any]:
        """Handle budget-related queries."""
        budget_df = context.data_context.get("budget_df")
        ppra_rates = context.data_context.get("ppra_rates")
        geolocator = context.data_context.get("geolocator")
        
        if budget_df is None or budget_df.empty:
            return {
                "summary": "No budget data loaded yet. Please upload a budget CSV file to analyze.",
                "raw": {},
                "action": "Please provide budget data"
            }
        
        try:
            result = self.run_budget_analysis(budget_df, ppra_rates, geolocator)
            return result
        except Exception as e:
            return {
                "summary": f"Error analyzing budget: {str(e)}",
                "raw": {},
                "error": True
            }

    def _handle_procurement_query(self, user_message: str, context: ConversationContext) -> Dict[str, Any]:
        """Handle procurement/tender queries."""
        tender_df = context.data_context.get("tender_df")
        ppra_rates = context.data_context.get("ppra_rates")
        
        if tender_df is None or tender_df.empty:
            return {
                "summary": "No tender data loaded yet. Please upload a tender/procurement CSV file.",
                "raw": {},
                "action": "Please provide tender data"
            }
        
        try:
            result = self.run_procurement_analysis(tender_df, ppra_rates)
            return result
        except Exception as e:
            return {
                "summary": f"Error analyzing procurement: {str(e)}",
                "raw": {},
                "error": True
            }

    def _handle_expense_query(self, user_message: str, context: ConversationContext) -> Dict[str, Any]:
        """Handle expense/claim queries."""
        expense_df = context.data_context.get("expense_df")
        etims_api = context.data_context.get("etims_api")
        src_rates = context.data_context.get("src_rates")
        
        if expense_df is None or expense_df.empty:
            return {
                "summary": "No expense data loaded yet. Please upload an expense CSV file.",
                "raw": {},
                "action": "Please provide expense data"
            }
        
        try:
            result = self.run_expense_analysis(expense_df, etims_api, src_rates)
            return result
        except Exception as e:
            return {
                "summary": f"Error analyzing expenses: {str(e)}",
                "raw": {},
                "error": True
            }

    def _handle_cross_channel_query(self, user_message: str, context: ConversationContext) -> Dict[str, Any]:
        """Handle cross-channel (budget + procurement + expense) queries."""
        budget_df = context.data_context.get("budget_df")
        tender_df = context.data_context.get("tender_df")
        expense_df = context.data_context.get("expense_df")
        
        if (budget_df is None or budget_df.empty) or \
           (tender_df is None or tender_df.empty) or \
           (expense_df is None or expense_df.empty):
            return {
                "summary": "Cross-channel analysis requires all three datasets: budget, tenders, and expenses. Please upload all files.",
                "raw": {},
                "action": "Missing data"
            }
        
        try:
            result = self.run_cross_analysis(budget_df, tender_df, expense_df)
            return result
        except Exception as e:
            return {
                "summary": f"Error in cross-channel analysis: {str(e)}",
                "raw": {},
                "error": True
            }

    def _handle_general_query(self, user_message: str, context: ConversationContext) -> Dict[str, Any]:
        """
        Handle general questions about the system.
        Can be extended with LLM integration (OpenAI, Anthropic, etc.)
        """
        response_text = self._generate_help_response(user_message, context)
        return {
            "summary": response_text,
            "raw": {
                "query_type": "general",
                "conversation_context": len(context.history)
            }
        }

    def _generate_help_response(self, user_message: str, context: ConversationContext) -> str:
        """Generate helpful response for general queries using LLM."""
        llm = get_llm()
        
        # Use LLM if available, otherwise use rule-based fallback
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

    def handle_request(self, text, budget_df=None, tender_df=None, expense_df=None, ppra_rates=None, geolocator=None):
        """Main entry point: decides what to do based on the intent."""
        intent = self.understand_intent(text)

        # ---------------------------
        # Missing documents check
        # ---------------------------
        if intent == "budget" and (budget_df is None or budget_df.empty):
            return {"summary": "Please upload a Budget CSV to analyze.", "raw": {}}
        if intent == "procurement" and (tender_df is None or tender_df.empty):
            return {"summary": "Please upload a Tender CSV to analyze.", "raw": {}}
        if intent == "expense" and (expense_df is None or expense_df.empty):
            return {"summary": "Please upload an Expense CSV to analyze.", "raw": {}}

        # ---------------------------
        # Domain-specific analysis
        # ---------------------------
        if intent == "budget":
            return self.run_budget_analysis(budget_df, ppra_rates, geolocator)
        if intent == "procurement":
            return self.run_procurement_analysis(tender_df, ppra_rates)
        if intent == "expense":
            return self.run_expense_analysis(expense_df, None, None)
        if intent == "cross":
            return self.run_cross_analysis(budget_df, tender_df, expense_df)

        # ---------------------------
        # General Natural Language Query
        # ---------------------------
        return self.general_query(text)

    # ---------------------------
    # Existing model calls
    # ---------------------------
    def run_budget_analysis(self, budget_df, ppra_rates, geolocator):
        model = BudgetAnalyzer(budget_df)
        results = model.run_all_checks(ppra_rates, geolocator)
        return {"summary": self.summarize_results("Budget", results), "raw": results}

    def run_procurement_analysis(self, tender_df, ppra_rates):
        model = ProcurementAnalyzer(tender_df)
        results = model.run_all_checks(ppra_rates)
        return {"summary": self.summarize_results("Procurement", results), "raw": results}

    def run_expense_analysis(self, exp_df, etims_api, src_rates):
        model = ExpenseAnalyzer(exp_df)
        results = model.run_all_checks(etims_api, src_rates)
        return {"summary": self.summarize_results("Expenses", results), "raw": results}

    def run_cross_analysis(self, bdf, tdf, edf):
        engine = CrossChannelEngine()
        merged = engine.correlate_budget_procurement(bdf, tdf)
        mismatch = engine.detect_project_mismatch(merged)
        travel = engine.link_travel_to_tender(tdf, edf)
        return {
            "summary": self.summarize_cross(mismatch, travel),
            "raw": {
                "budget_vs_procurement": mismatch.to_dict(orient="records"),
                "tender_vs_expense": travel.to_dict(orient="records")
            }
        }

    # ---------------------------
    # Summarizers
    # ---------------------------
    def summarize_results(self, label, results):
        parts = []
        for key, df in results.items():
            count = len(df)
            if count > 0:
                parts.append(f"{count} {key.replace('_', ' ')} found")
        return f"All {label} checks passed. No issues detected." if not parts else f"Issues detected: " + ", ".join(parts)

    def summarize_cross(self, mismatch, travel):
        msg = []
        if len(mismatch) > 0:
            msg.append(f"{len(mismatch)} budget-tender mismatches")
        if len(travel) > 0:
            msg.append(f"{len(travel)} suspicious tender-travel claims")
        return " | ".join(msg) if msg else "Cross-channel analysis shows no anomalies."
    
    def enhance_summary_with_llm(self, analysis_type: str, summary: str, raw_results: Dict) -> str:
        """
        Enhance summary with LLM-generated insights.
        Falls back to original summary if LLM unavailable.
        """
        try:
            llm = get_llm()
            if not llm.is_available():
                return summary
            
            enhanced = llm.summarize_analysis(
                analysis_type=analysis_type,
                findings=raw_results,
                user_question=None
            )
            return enhanced if enhanced else summary
        
        except Exception:
            # Silently fall back to original summary
            return summary

    # ---------------------------
    # General Query Handler
    # ---------------------------
    def general_query(self, text):
        """
        Here you could integrate a real LLM or search API:
        e.g., OpenAI GPT API, Google Custom Search, Wikipedia lookup, etc.
        """
        # For now, a placeholder response
        return {
            "summary": f"I'm a hybrid AI. I detected a general query: '{text}'. You can also upload relevant budget, tender, or expense files for analysis.",
            "raw": {}
        }
