import streamlit as st
import pandas as pd
import json
import uuid
import sys
import os
from datetime import datetime

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.brain.agent import SafariBrainAI

st.set_page_config(
    page_title="SAFARI AI - Financial Assistant",
    page_icon="🦁",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "brain" not in st.session_state:
    st.session_state.brain = SafariBrainAI()

st.markdown("<h1 style='text-align: center;'>🦁 SAFARI AI</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #666;'>Financial Intelligence Assistant</p>", unsafe_allow_html=True)

with st.sidebar:
    st.header("📁 Upload Data Files")
    uploaded_budget = st.file_uploader("Upload Budget CSV", type="csv", key="budget_file")
    uploaded_tender = st.file_uploader("Upload Tender/Procurement CSV", type="csv", key="tender_file")
    uploaded_expense = st.file_uploader("Upload Expense CSV", type="csv", key="expense_file")
    
    st.divider()
    st.markdown("### 📊 How it works:\n1. Upload files\n2. Ask questions\n3. Get insights")

st.subheader("💬 Chat with SAFARI AI")

for message in st.session_state.chat_history:
    if message["role"] == "user":
        with st.chat_message("user"):
            st.write(message["content"])
    else:
        with st.chat_message("assistant"):
            st.write(message["content"])
            if "intent" in message:
                st.caption(f"Intent: {message['intent']}")

user_input = st.chat_input("Ask me anything about your financial data...")

if user_input:
    st.session_state.chat_history.append({"role": "user", "content": user_input})
    
    data_context = {}
    if uploaded_budget is not None:
        try:
            budget_df = pd.read_csv(uploaded_budget)
            data_context["budget"] = budget_df.to_dict(orient="records")[:10]
        except Exception as e:
            st.error(f"Error reading budget file: {e}")
    
    if uploaded_tender is not None:
        try:
            tender_df = pd.read_csv(uploaded_tender)
            data_context["procurement"] = tender_df.to_dict(orient="records")[:10]
        except Exception as e:
            st.error(f"Error reading tender file: {e}")
    
    if uploaded_expense is not None:
        try:
            expense_df = pd.read_csv(uploaded_expense)
            data_context["expense"] = expense_df.to_dict(orient="records")[:10]
        except Exception as e:
            st.error(f"Error reading expense file: {e}")
    
    try:
        response = st.session_state.brain.chat(
            user_input,
            session_id=st.session_state.session_id,
            data_context=data_context if data_context else None
        )
        
        assistant_message = {
            "role": "assistant",
            "content": response.get("response", "Sorry, I couldn't process that."),
            "intent": response.get("intent", "general")
        }
        st.session_state.chat_history.append(assistant_message)
        st.rerun()
        
    except Exception as e:
        st.error(f"Error: {str(e)}")
        st.session_state.chat_history.append({"role": "assistant", "content": f"Error: {str(e)}"})
