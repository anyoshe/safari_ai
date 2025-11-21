"""
Integration tests for SAFARI AI Chatbot API endpoints.
"""

import requests
import json
import pandas as pd

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint."""
    print("\n✓ Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/")
    assert response.status_code == 200
    print(f"  Response: {response.json()}")


def test_chat_endpoint():
    """Test the new chat endpoint."""
    print("\n✓ Testing /ai/chat endpoint...")
    
    payload = {
        "session_id": "test_session_001",
        "message": "Hi, what can you help me with?"
    }
    
    response = requests.post(f"{BASE_URL}/ai/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    print(f"  Intent: {data['intent']}")
    print(f"  Summary: {data['summary'][:100]}...")
    assert data["session_id"] == "test_session_001"


def test_chat_with_budget_data():
    """Test chat with budget data."""
    print("\n✓ Testing /ai/chat with budget data...")
    
    budget_data = [
        {
            "item": "Project A",
            "project_name": "School Construction",
            "amount": 1000000,
            "location": "Nairobi",
            "project_code": "EDU001",
            "budget_location": "County HQ"
        }
    ]
    
    payload = {
        "session_id": "test_budget_session",
        "message": "Analyze our budget for issues",
        "budget": budget_data
    }
    
    response = requests.post(f"{BASE_URL}/ai/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    print(f"  Intent: {data['intent']}")
    print(f"  Summary: {data['summary']}")
    assert data["intent"] == "budget"


def test_conversation_history():
    """Test getting conversation history."""
    print("\n✓ Testing /ai/conversation endpoint...")
    
    # First, send a message
    payload = {
        "session_id": "test_history_session",
        "message": "What features do you have?"
    }
    requests.post(f"{BASE_URL}/ai/chat", json=payload)
    
    # Then get history
    response = requests.get(f"{BASE_URL}/ai/conversation/test_history_session")
    assert response.status_code == 200
    data = response.json()
    print(f"  Messages: {data['message_count']}")
    print(f"  Last intent: {data['last_intent']}")
    assert data["message_count"] >= 2  # User + Assistant


def test_sample_data():
    """Test sample data endpoint."""
    print("\n✓ Testing /ai/sample-data endpoint...")
    
    response = requests.get(f"{BASE_URL}/ai/sample-data")
    assert response.status_code == 200
    data = response.json()
    print(f"  Budget rows: {len(data.get('budget', []))}")
    print(f"  Tender rows: {len(data.get('tenders', []))}")
    print(f"  Expense rows: {len(data.get('expenses', []))}")


def test_clear_session():
    """Test clearing a session."""
    print("\n✓ Testing /ai/clear-session endpoint...")
    
    # Create a session
    payload = {"session_id": "test_clear", "message": "Hello"}
    requests.post(f"{BASE_URL}/ai/chat", json=payload)
    
    # Clear it
    response = requests.post(f"{BASE_URL}/ai/clear-session/test_clear")
    assert response.status_code == 200
    data = response.json()
    print(f"  Status: {data['status']}")
    assert data["status"] == "success"


def test_multi_turn():
    """Test multi-turn conversation."""
    print("\n✓ Testing multi-turn conversation...")
    
    session_id = "test_multi_turn"
    
    # Turn 1
    print("  Turn 1: Help")
    r1 = requests.post(f"{BASE_URL}/ai/chat", json={
        "session_id": session_id,
        "message": "Hi, I'm new here. What can you help with?"
    })
    assert r1.status_code == 200
    
    # Turn 2
    print("  Turn 2: Budget analysis")
    r2 = requests.post(f"{BASE_URL}/ai/chat", json={
        "session_id": session_id,
        "message": "Can you analyze budgets?",
        "budget": [{"item": "Project A", "amount": 1000, "location": "Nairobi", "project_name": "P1", "project_code": "A", "budget_location": "Nairobi"}]
    })
    assert r2.status_code == 200
    
    # Verify history
    r_hist = requests.get(f"{BASE_URL}/ai/conversation/{session_id}")
    assert r_hist.status_code == 200
    hist_data = r_hist.json()
    print(f"  Total messages: {hist_data['message_count']}")
    assert hist_data["message_count"] >= 4  # 2 turns = 4 messages


def run_all_tests():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("  SAFARI AI API Integration Tests")
    print("=" * 60)
    print("\n⚠️  Make sure FastAPI server is running:")
    print("   → uvicorn backend.main:app --reload")
    
    try:
        tests = [
            test_health,
            test_chat_endpoint,
            test_chat_with_budget_data,
            test_conversation_history,
            test_sample_data,
            test_clear_session,
            test_multi_turn,
        ]
        
        for test in tests:
            try:
                test()
            except requests.exceptions.ConnectionError:
                print("❌ ERROR: Could not connect to server at", BASE_URL)
                print("   Make sure to run: uvicorn backend.main:app --reload")
                return
            except AssertionError as e:
                print(f"❌ FAILED: {str(e)}")
                return
            except Exception as e:
                print(f"❌ ERROR: {str(e)}")
                return
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED!")
        print("=" * 60)
        print("\nNext steps:")
        print("  1. Try the Streamlit UI: streamlit run frontend/5_AI_Chatbot.py")
        print("  2. Explore API docs: http://localhost:8000/docs")
        print("  3. Upload real data and test comprehensive analysis")
        
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")


if __name__ == "__main__":
    run_all_tests()
