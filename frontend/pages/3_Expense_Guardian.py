import streamlit as st
import pandas as pd
import requests

st.title("💸 Expense Guardian")

uploaded_file = st.file_uploader("Upload Expense Claims CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.subheader("Preview")
    st.dataframe(df.head())

    if st.button("Analyze Expenses"):
        try:
            response = requests.post(
                "http://127.0.0.1:8000/expense/analyze",
                json=df.to_dict(orient="records")
            )
            result = response.json()

            st.success("Expense analysis complete!")

            st.subheader("Duplicate Claims")
            st.dataframe(result.get("duplicates"))

            st.subheader("Invalid Invoices")
            st.dataframe(result.get("invalid_invoices"))

            st.subheader("Per-Diem Overclaims")
            st.dataframe(result.get("over_claims"))

        except Exception as e:
            st.error(f"Error contacting backend: {e}")
