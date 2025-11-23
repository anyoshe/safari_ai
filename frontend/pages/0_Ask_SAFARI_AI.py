"""
SAFARI AI Chat Interface
Direct chat with the AI - ask questions about budgets, procurement, expenses, and more
"""

import streamlit as st
import requests
import os
from datetime import datetime

st.set_page_config(page_title="Ask SAFARI AI", layout="wide")

st.title("🤖 Ask SAFARI AI")
st.markdown("Chat with your AI financial analysis assistant. Ask about budgets, procurement, expenses, or any financial questions.")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = f"streamlit_{datetime.now().timestamp()}"

# Backend API URL
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask me anything about your financial data..."):
    # Add user message to history
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get response from backend
    with st.chat_message("assistant"):
        try:
            # Call backend API
            response = requests.post(
                f"{BACKEND_URL}/ai/chat",
                json={
                    "message": prompt,
                    "session_id": st.session_state.session_id
                },
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                assistant_message = data.get("response", {}).get("summary", "I'm not sure how to respond.")
                
                # Display response
                st.markdown(assistant_message)
                
                # Add to history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": assistant_message
                })
                
                # Show metadata
                with st.expander("📊 Analysis Details"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Intent Detected", data.get("intent", "unknown").upper())
                    with col2:
                        st.metric("Conversation Turn", data.get("conversation_length", 0))
            else:
                error_msg = f"Backend error: {response.status_code}"
                st.error(error_msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg
                })
        
        except requests.exceptions.ConnectionError:
            error_msg = "❌ Cannot connect to backend. Make sure it's running on port 8000."
            st.error(error_msg)
            st.session_state.messages.append({
                "role": "assistant",
                "content": error_msg
            })
        except Exception as e:
            error_msg = f"❌ Error: {str(e)}"
            st.error(error_msg)
            st.session_state.messages.append({
                "role": "assistant",
                "content": error_msg
            })

# Sidebar info
with st.sidebar:
    st.markdown("### 💡 Tips")
    st.markdown("""
    - Ask about **budgets**: "Analyze budget inflation"
    - Ask about **procurement**: "Check for overpriced bids"
    - Ask about **expenses**: "Find duplicate expense claims"
    - Ask **general questions**: "What is PPRA?"
    - Use **session persistence**: Your conversation is remembered
    """)
    
    # st.markdown("### 🔗 Quick Links")
    # st.markdown(f"- [Budget Analyzer](/1_Budget_Analyzer)")
    # st.markdown(f"- [Procurement Hub](/2_Procurement_Hub)")
    # st.markdown(f"- [Expense Guardian](/3_Expense_Guardian)")
    # st.markdown(f"- [Cross-Channel Analysis](/4_Cross_Channel)")
    
    # Clear chat button
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.session_state.session_id = f"streamlit_{datetime.now().timestamp()}"
        st.rerun()
