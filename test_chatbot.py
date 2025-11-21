"""
Test script for SAFARI AI Chatbot with multi-turn conversation support.
Demonstrates conversation history, intent detection, and model routing.
"""

import pandas as pd
from backend.brain.agent import SafariBrainAI


def create_dummy_geolocator():
    """Create a dummy geolocator for testing."""
    class DummyGeolocator:
        def validate(self, loc):
            return bool(loc and str(loc).strip())
    return DummyGeolocator()


def create_dummy_etims():
    """Create a dummy ETIMS API for testing."""
    class DummyETIMS:
        def validate(self, invoice_number):
            return bool(invoice_number and str(invoice_number).strip())
    return DummyETIMS()


def test_chatbot_flow():
    """Test multi-turn chatbot conversation."""
    print("\n" + "=" * 70)
    print("SAFARI AI CHATBOT - MULTI-TURN CONVERSATION TEST")
    print("=" * 70)
    
    brain = SafariBrainAI()
    session_id = "test_session_001"
    
    # Prepare sample data
    sample_budget = [
        {"item": "Project A", "project_name": "Project A", "amount": 1000, "location": "Nairobi", 
         "project_code": "A", "budget_location": "Nairobi"},
        {"item": "Project B", "project_name": "Project B", "amount": 2000, "location": "Mombasa",
         "project_code": "B", "budget_location": "Mombasa"}
    ]
    
    sample_tenders = [
        {"tender_id": 1, "item": "Project A", "project_name": "Project A", "amount": 950, 
         "bid_price": 950, "tax_compliant": True, "documents_complete": True, 
         "project_code": "A", "tender_location": "Nairobi", "geolocation_match": True},
        {"tender_id": 2, "item": "Project B", "project_name": "Project B", "amount": 2100, 
         "bid_price": 2100, "tax_compliant": True, "documents_complete": True, 
         "project_code": "B", "tender_location": "Mombasa", "geolocation_match": True}
    ]
    
    sample_expenses = [
        {"expense_id": 1, "project_name": "Project A", "project_code": "A", "staff_id": 101, 
         "date": "2025-11-01", "purpose": "Travel", "invoice_number": "INV001", 
         "destination": "Nairobi", "claimed_amount": 500},
        {"expense_id": 2, "project_name": "Project B", "project_code": "B", "staff_id": 102, 
         "date": "2025-11-02", "purpose": "Supplies", "invoice_number": "INV002", 
         "destination": "Mombasa", "claimed_amount": 1800}
    ]
    
    dummy_ppra_rates = pd.DataFrame([
        {"item": "Project A", "ppra_rate": 1500},
        {"item": "Project B", "ppra_rate": 2500}
    ])
    
    dummy_src_rates = pd.DataFrame([
        {"destination": "Nairobi", "src_rate": 1000},
        {"destination": "Mombasa", "src_rate": 500}
    ])
    
    geolocator = create_dummy_geolocator()
    etims_api = create_dummy_etims()
    
    # Convert to DataFrames
    budget_df = pd.DataFrame(sample_budget)
    tender_df = pd.DataFrame(sample_tenders)
    expense_df = pd.DataFrame(sample_expenses)
    
    # ==================== TURN 1: Help ====================
    print("\n[USER]: Hi, I'm new here. What can you help me with?")
    response = brain.chat(
        session_id=session_id,
        user_message="Hi, I'm new here. What can you help me with?",
        budget_df=budget_df,
        tender_df=tender_df,
        expense_df=expense_df,
        ppra_rates=dummy_ppra_rates,
        src_rates=dummy_src_rates,
        geolocator=geolocator,
        etims_api=etims_api
    )
    print(f"[ASSISTANT]: {response['response']['summary']}")
    print(f"   (Intent: {response['intent']}, Conversation length: {response['conversation_length']})")
    
    # ==================== TURN 2: Budget Analysis ====================
    print("\n[USER]: Can you analyze our budget for me?")
    response = brain.chat(
        session_id=session_id,
        user_message="Can you analyze our budget for me?",
        budget_df=budget_df,
        tender_df=tender_df,
        expense_df=expense_df,
        ppra_rates=dummy_ppra_rates,
        src_rates=dummy_src_rates,
        geolocator=geolocator,
        etims_api=etims_api
    )
    print(f"[ASSISTANT]: {response['response']['summary']}")
    print(f"   (Intent: {response['intent']}, Conversation length: {response['conversation_length']})")
    
    # ==================== TURN 3: Follow-up (contextual) ====================
    print("\n[USER]: What about the tenders?")
    response = brain.chat(
        session_id=session_id,
        user_message="What about the tenders?",
        budget_df=budget_df,
        tender_df=tender_df,
        expense_df=expense_df,
        ppra_rates=dummy_ppra_rates,
        src_rates=dummy_src_rates,
        geolocator=geolocator,
        etims_api=etims_api
    )
    print(f"[ASSISTANT]: {response['response']['summary']}")
    print(f"   (Intent: {response['intent']}, Conversation length: {response['conversation_length']})")
    
    # ==================== TURN 4: Explicit Procurement Query ====================
    print("\n[USER]: Let me check procurement issues.")
    response = brain.chat(
        session_id=session_id,
        user_message="Let me check procurement issues.",
        budget_df=budget_df,
        tender_df=tender_df,
        expense_df=expense_df,
        ppra_rates=dummy_ppra_rates,
        src_rates=dummy_src_rates,
        geolocator=geolocator,
        etims_api=etims_api
    )
    print(f"[ASSISTANT]: {response['response']['summary']}")
    print(f"   (Intent: {response['intent']}, Conversation length: {response['conversation_length']})")
    
    # ==================== TURN 5: Expense Analysis ====================
    print("\n[USER]: Now audit the expenses.")
    response = brain.chat(
        session_id=session_id,
        user_message="Now audit the expenses.",
        budget_df=budget_df,
        tender_df=tender_df,
        expense_df=expense_df,
        ppra_rates=dummy_ppra_rates,
        src_rates=dummy_src_rates,
        geolocator=geolocator,
        etims_api=etims_api
    )
    print(f"[ASSISTANT]: {response['response']['summary']}")
    print(f"   (Intent: {response['intent']}, Conversation length: {response['conversation_length']})")
    
    # ==================== TURN 6: Cross-Channel ====================
    print("\n[USER]: Can you cross-check all three against each other?")
    response = brain.chat(
        session_id=session_id,
        user_message="Can you cross-check all three against each other?",
        budget_df=budget_df,
        tender_df=tender_df,
        expense_df=expense_df,
        ppra_rates=dummy_ppra_rates,
        src_rates=dummy_src_rates,
        geolocator=geolocator,
        etims_api=etims_api
    )
    print(f"[ASSISTANT]: {response['response']['summary']}")
    print(f"   (Intent: {response['intent']}, Conversation length: {response['conversation_length']})")
    
    # ==================== TURN 7: Get Conversation Summary ====================
    print("\n" + "=" * 70)
    print("CONVERSATION SUMMARY")
    print("=" * 70)
    context = brain.get_or_create_session(session_id)
    print(f"Session ID: {session_id}")
    print(f"Total messages: {len(context.history)}")
    print(f"Last intent: {context.last_intent}")
    print("\nMessage History:")
    for i, msg in enumerate(context.history, 1):
        role = msg['role'].upper()
        content = msg['content'][:80] + "..." if len(msg['content']) > 80 else msg['content']
        print(f"  {i}. {role}: {content}")
    
    print("\n" + "=" * 70)
    print("✓ CHATBOT TEST COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    test_chatbot_flow()
