import streamlit as st
import pandas as pd
import json
import uuid
import sys
import os
from datetime import datetime
import requests

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.brain.agent import SafariBrainAI

# st.set_page_config(
#     page_title="SAFARI AI - Financial Assistant",
#     page_icon="🦁",
#     layout="wide",
#     initial_sidebar_state="expanded"
# )

# if "session_id" not in st.session_state:
#     st.session_state.session_id = str(uuid.uuid4())

# if "chat_history" not in st.session_state:
#     st.session_state.chat_history = []

# if "brain" not in st.session_state:
#     st.session_state.brain = SafariBrainAI()

# st.markdown("<h1 style='text-align: center;'>🦁 SAFARI AI</h1>", unsafe_allow_html=True)
# st.markdown("<p style='text-align: center; color: #666;'>Financial Intelligence Assistant</p>", unsafe_allow_html=True)

# with st.sidebar:
#     st.header("📁 Upload Data Files")
#     uploaded_budget = st.file_uploader("Upload Budget CSV", type="csv", key="budget_file")
#     uploaded_tender = st.file_uploader("Upload Tender/Procurement CSV", type="csv", key="tender_file")
#     uploaded_expense = st.file_uploader("Upload Expense CSV", type="csv", key="expense_file")
    
#     st.divider()
#     st.markdown("### 📊 How it works:\n1. Upload files\n2. Ask questions\n3. Get insights")

# st.subheader("💬 Chat with SAFARI AI")

# for message in st.session_state.chat_history:
#     if message["role"] == "user":
#         with st.chat_message("user"):
#             st.write(message["content"])
#     else:
#         with st.chat_message("assistant"):
#             st.write(message["content"])
#             if "intent" in message:
#                 st.caption(f"Intent: {message['intent']}")

# user_input = st.chat_input("Ask me anything about your financial data...")

# if user_input:
#     st.session_state.chat_history.append({"role": "user", "content": user_input})
    
#     data_context = {}
#     if uploaded_budget is not None:
#         try:
#             budget_df = pd.read_csv(uploaded_budget)
#             data_context["budget"] = budget_df.to_dict(orient="records")[:10]
#         except Exception as e:
#             st.error(f"Error reading budget file: {e}")
    
#     if uploaded_tender is not None:
#         try:
#             tender_df = pd.read_csv(uploaded_tender)
#             data_context["procurement"] = tender_df.to_dict(orient="records")[:10]
#         except Exception as e:
#             st.error(f"Error reading tender file: {e}")
    
#     if uploaded_expense is not None:
#         try:
#             expense_df = pd.read_csv(uploaded_expense)
#             data_context["expense"] = expense_df.to_dict(orient="records")[:10]
#         except Exception as e:
#             st.error(f"Error reading expense file: {e}")
    
#     try:
#         response = st.session_state.brain.chat(
#             user_input,
#             session_id=st.session_state.session_id,
#             data_context=data_context if data_context else None
#         )
        
#         assistant_message = {
#             "role": "assistant",
#             "content": response.get("response", "Sorry, I couldn't process that."),
#             "intent": response.get("intent", "general")
#         }
#         st.session_state.chat_history.append(assistant_message)
#         st.rerun()
        
#     except Exception as e:
#         st.error(f"Error: {str(e)}")
#         st.session_state.chat_history.append({"role": "assistant", "content": f"Error: {str(e)}"})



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

# Hide Streamlit's multipage navigation (keeps pages code functional)
st.markdown(
    """
    <style>
    [data-testid="stSidebarNav"] { display: none !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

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
