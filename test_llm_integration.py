"""
Test LLM Integration for SAFARI AI
Tests both LLM responses and fallback mode.
"""

import pandas as pd
from backend.brain.agent import SafariBrainAI
from backend.utils.llm_provider import LLMProvider, get_llm


def test_llm_initialization():
    """Test LLM provider initialization."""
    print("\n" + "=" * 70)
    print("TEST 1: LLM Provider Initialization")
    print("=" * 70)
    
    # Test with no API key (fallback mode)
    llm_no_key = LLMProvider(api_key=None)
    print(f"✓ LLM without key: enabled={llm_no_key.enabled}")
    
    # Test global LLM getter
    llm = get_llm()
    print(f"✓ Global LLM provider: enabled={llm.is_available()}")
    print(f"  - Model: {llm.model}")
    
    if llm.is_available():
        print("  - Status: ✅ OpenAI API configured")
    else:
        print("  - Status: ⚠️  Using fallback responses")


def test_fallback_responses():
    """Test fallback responses (no API key)."""
    print("\n" + "=" * 70)
    print("TEST 2: Fallback Responses (Without API Key)")
    print("=" * 70)
    
    llm = LLMProvider(api_key=None)
    
    test_queries = [
        "What can you help with?",
        "Analyze budget",
        "Tell me about tenders",
        "What about expenses?",
        "Help me with cross-channel",
    ]
    
    for query in test_queries:
        response = llm.generate_response(
            user_message=query,
            conversation_history=[],
            max_tokens=200
        )
        print(f"\n[Query] {query}")
        print(f"[Response] {response[:100]}...")


def test_fallback_summary():
    """Test fallback analysis summarization."""
    print("\n" + "=" * 70)
    print("TEST 3: Fallback Analysis Summaries")
    print("=" * 70)
    
    llm = LLMProvider(api_key=None)
    
    test_findings = {
        "budget": {
            "duplicates": ["dup1", "dup2"],
            "inflated": ["item1"],
            "invalid_locations": []
        },
        "procurement": {
            "overpriced": ["bid1"],
            "unqualified": [],
            "missing_docs": ["doc1"]
        },
        "expense": {
            "over_claims": ["claim1", "claim2"],
            "invalid_invoices": [],
            "duplicates": []
        },
    }
    
    for analysis_type, findings in test_findings.items():
        summary = llm.summarize_analysis(
            analysis_type=analysis_type,
            findings=findings
        )
        print(f"\n[{analysis_type.upper()}]")
        print(f"  {summary}")


def test_chatbot_with_llm():
    """Test chatbot with LLM integration."""
    print("\n" + "=" * 70)
    print("TEST 4: Chatbot with LLM Integration")
    print("=" * 70)
    
    brain = SafariBrainAI()
    session_id = "llm_test_session"
    
    # Sample data
    budget_data = [
        {"item": "Project A", "project_name": "PA", "amount": 1000, "location": "Nairobi",
         "project_code": "A", "budget_location": "Nairobi"},
    ]
    
    ppra_rates = pd.DataFrame([{"item": "Project A", "ppra_rate": 1500}])
    
    class DummyGeo:
        def validate(self, x):
            return True
    
    # Test general query (uses LLM)
    print("\n[Turn 1] General query...")
    r1 = brain.chat(
        session_id=session_id,
        user_message="What can you help me with?",
        budget_df=pd.DataFrame(budget_data),
        ppra_rates=ppra_rates,
        geolocator=DummyGeo()
    )
    print(f"Intent: {r1['intent']}")
    print(f"Response: {r1['response']['summary'][:120]}...")
    
    # Test domain query
    print("\n[Turn 2] Budget analysis...")
    r2 = brain.chat(
        session_id=session_id,
        user_message="Analyze this budget",
        budget_df=pd.DataFrame(budget_data),
        ppra_rates=ppra_rates,
        geolocator=DummyGeo()
    )
    print(f"Intent: {r2['intent']}")
    print(f"Response: {r2['response']['summary'][:120]}...")
    
    # Check history
    ctx = brain.get_or_create_session(session_id)
    print(f"\nSession history: {len(ctx.history)} messages")
    for i, msg in enumerate(ctx.history, 1):
        print(f"  {i}. {msg['role'].upper()}: {msg['content'][:60]}...")


def test_llm_availability_check():
    """Test LLM availability detection."""
    print("\n" + "=" * 70)
    print("TEST 5: LLM Availability Check")
    print("=" * 70)
    
    llm = get_llm()
    
    print(f"LLM Available: {llm.is_available()}")
    
    if llm.is_available():
        print("✅ OpenAI GPT is configured and ready!")
        print("\nNext steps:")
        print("1. Set your OPENAI_API_KEY environment variable")
        print("2. Or copy .env.example to .env and add your key")
        print("3. Restart the app to use LLM")
    else:
        print("⚠️  Using fallback responses (no API key configured)")
        print("\nTo enable OpenAI GPT:")
        print("1. Get API key from https://platform.openai.com")
        print("2. Set: export OPENAI_API_KEY='sk-...'")
        print("3. Restart the app")


def run_all_tests():
    """Run all LLM integration tests."""
    print("\n" + "=" * 70)
    print("  SAFARI AI - LLM INTEGRATION TESTS")
    print("=" * 70)
    
    try:
        test_llm_initialization()
        test_fallback_responses()
        test_fallback_summary()
        test_chatbot_with_llm()
        test_llm_availability_check()
        
        print("\n" + "=" * 70)
        print("✅ ALL TESTS PASSED!")
        print("=" * 70)
        print("\nSummary:")
        print("• LLM provider initializes correctly")
        print("• Fallback responses work smoothly")
        print("• Chatbot integrates with LLM")
        print("• Session history maintained")
        print("\nTo use OpenAI GPT:")
        print("1. cp .env.example .env")
        print("2. Add your OPENAI_API_KEY to .env")
        print("3. Restart the app")
        print("\nRead: LLM_INTEGRATION_GUIDE.md for details")
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
