"""
Streamlit Chatbot Interface for SAFARI AI
Provides a user-friendly chat interface with file upload and conversation history.
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backend.brain.agent import SafariBrainAI


# Initialize session state
if "session_id" not in st.session_state:
    st.session_state.session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

if "brain" not in st.session_state:
    st.session_state.brain = SafariBrainAI()

if "messages" not in st.session_state:
    st.session_state.messages = []


# Page config
st.set_page_config(
    page_title="SAFARI AI Chatbot",
    page_icon="🦁",
    layout="wide"
)

st.title("🦁 SAFARI AI Financial Analysis Chatbot")
st.markdown("---")

# ==================== SIDEBAR ====================
with st.sidebar:
    st.header("📊 Data Management")
    
    # File uploaders
    budget_file = st.file_uploader("📈 Upload Budget CSV", type="csv", key="budget")
    tender_file = st.file_uploader("🤝 Upload Tender CSV", type="csv", key="tender")
    expense_file = st.file_uploader("💰 Upload Expense CSV", type="csv", key="expense")
    
    # Store uploaded data in session state
    if budget_file:
        st.session_state.budget_df = pd.read_csv(budget_file)
        st.success(f"Budget loaded: {len(st.session_state.budget_df)} rows")
    else:
        st.session_state.budget_df = None
    
    if tender_file:
        st.session_state.tender_df = pd.read_csv(tender_file)
        st.success(f"Tender loaded: {len(st.session_state.tender_df)} rows")
    else:
        st.session_state.tender_df = None
    
    if expense_file:
        st.session_state.expense_df = pd.read_csv(expense_file)
        st.success(f"Expense loaded: {len(st.session_state.expense_df)} rows")
    else:
        st.session_state.expense_df = None
    
    st.markdown("---")
    
    # Session info
    st.header("ℹ️ Session Info")
    st.write(f"**Session ID:** {st.session_state.session_id}")
    st.write(f"**Messages:** {len(st.session_state.messages)}")
    
    # Clear button
    if st.button("🔄 Clear Conversation"):
        st.session_state.messages = []
        st.session_state.brain.conversations.pop(st.session_state.session_id, None)
        st.rerun()
    
    st.markdown("---")
    
    # Help section
    with st.expander("❓ Help & Commands"):
        st.markdown("""
        ### Available Commands:
        - **"Analyze budget"** - Run budget analysis
        - **"Check tenders"** - Analyze procurement
        - **"Audit expenses"** - Review expense claims
        - **"Cross-check"** - Correlate all datasets
        - **"Help"** - Show available features
        
        ### Data Format:
        Upload CSV files with proper headers:
        - **Budget**: item, project_name, amount, location, project_code, budget_location
        - **Tenders**: tender_id, item, project_name, amount, bid_price, tax_compliant, documents_complete, project_code, tender_location, geolocation_match
        - **Expenses**: expense_id, project_name, project_code, staff_id, date, purpose, invoice_number, destination, claimed_amount
        """)


# ==================== MAIN CHAT AREA ====================
st.header("💬 Chat")

# Display conversation history
chat_container = st.container()
with chat_container:
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.chat_message("user").write(msg["content"])
        else:
            st.chat_message("assistant").write(msg["content"])

# Input area
user_input = st.chat_input("Ask me about your budget, tenders, or expenses...")

if user_input:
    # Add user message to display
    st.session_state.messages.append({"role": "user", "content": user_input})
    with chat_container:
        st.chat_message("user").write(user_input)
    
    # Get data from session state
    budget_df = st.session_state.get("budget_df")
    tender_df = st.session_state.get("tender_df")
    expense_df = st.session_state.get("expense_df")
    
    # Create dummy utilities if needed
    class DummyGeolocator:
        def validate(self, loc):
            return bool(loc and str(loc).strip())
    
    class DummyETIMS:
        def validate(self, invoice_number):
            return bool(invoice_number and str(invoice_number).strip())
    
    # Prepare PPRA and SRC rates
    ppra_rates = pd.DataFrame([
        {"item": "Stationery", "ppra_rate": 100},
        {"item": "Travel", "ppra_rate": 2000},
        {"item": "Equipment", "ppra_rate": 5000},
    ])
    
    src_rates = pd.DataFrame([
        {"destination": "Nairobi", "src_rate": 1000},
        {"destination": "Mombasa", "src_rate": 500},
        {"destination": "Kisumu", "src_rate": 1500},
    ])
    
    # Call brain
    try:
        result = st.session_state.brain.chat(
            session_id=st.session_state.session_id,
            user_message=user_input,
            budget_df=budget_df,
            tender_df=tender_df,
            expense_df=expense_df,
            ppra_rates=ppra_rates,
            src_rates=src_rates,
            geolocator=DummyGeolocator(),
            etims_api=DummyETIMS()
        )
        
        response_text = result["response"].get("summary", "Error generating response")
        intent = result["intent"]
        
        # Add assistant message
        st.session_state.messages.append({"role": "assistant", "content": response_text})
        
        # Display response
        with chat_container:
            with st.chat_message("assistant"):
                st.write(response_text)
                
                # Show intent badge
                col1, col2 = st.columns([3, 1])
                with col2:
                    intent_colors = {
                        "budget": "🟦 Budget",
                        "procurement": "🟩 Procurement",
                        "expense": "🟨 Expense",
                        "cross": "🟪 Cross-Channel",
                        "general": "⬜ General"
                    }
                    st.caption(f"Intent: {intent_colors.get(intent, intent)}")
        
        # Show analysis details if available
        if result["response"].get("raw"):
            with st.expander("📋 Detailed Analysis"):
                st.json(result["response"]["raw"])
    
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        st.session_state.messages.append({"role": "assistant", "content": error_msg})
        with chat_container:
            st.chat_message("assistant").error(error_msg)

# ==================== FOOTER ====================
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: gray; font-size: 12px;">
    SAFARI AI v1.0 | Financial Analysis & Compliance Intelligence<br>
    Powered by Budget, Procurement, Expense & Cross-Channel Analysis Models
</div>
""", unsafe_allow_html=True)
