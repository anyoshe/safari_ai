import streamlit as st
import pandas as pd
import requests

st.title("🔗 Cross-Channel Intelligence")

st.markdown("Upload **budget**, **tender**, and **expense** datasets.")

budget_file = st.file_uploader("Budget CSV", type=["csv"], key="bud")
tender_file = st.file_uploader("Tender CSV", type=["csv"], key="ten")
expense_file = st.file_uploader("Expense CSV", type=["csv"], key="exp")

if budget_file and tender_file and expense_file:
    df_budget = pd.read_csv(budget_file)
    df_tender = pd.read_csv(tender_file)
    df_expense = pd.read_csv(expense_file)

    st.subheader("Preview")
    st.write("Budget")
    st.dataframe(df_budget.head())
    st.write("Tenders")
    st.dataframe(df_tender.head())
    st.write("Expenses")
    st.dataframe(df_expense.head())

    if st.button("Run Cross-Channel Correlation"):
        try:
            response = requests.post(
                "http://127.0.0.1:8000/cross/correlate",
                json={
                    "budget": df_budget.to_dict(orient="records"),
                    "tenders": df_tender.to_dict(orient="records"),
                    "expenses": df_expense.to_dict(orient="records")
                }
            )
            result = response.json()

            st.success("Cross-channel analysis complete!")

            st.subheader("Budget ↔ Procurement Mismatch")
            st.dataframe(result.get("budget_vs_procurement"))

            st.subheader("Tender ↔ Travel/Expense Mismatch")
            st.dataframe(result.get("tender_vs_expense"))

            st.subheader("Risk Scored Projects")
            st.dataframe(result.get("risk_scores"))

        except Exception as e:
            st.error(f"Backend communication error: {e}")
