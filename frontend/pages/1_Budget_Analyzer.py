import streamlit as st
import pandas as pd
import requests

st.title("📊 Budget Analyzer")

uploaded_file = st.file_uploader("Upload Budget CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.subheader("Preview")
    st.dataframe(df.head())

    if st.button("Analyze Budget"):
        try:
            response = requests.post(
                "http://127.0.0.1:8000/budget/analyze",
                json=df.to_dict(orient="records")
            )
            result = response.json()

            st.success("Budget analysis complete!")

            st.subheader("Duplicate Projects")
            st.dataframe(result.get("duplicates"))

            st.subheader("Inflated Costs")
            st.dataframe(result.get("inflated"))

            st.subheader("Invalid Locations")
            st.dataframe(result.get("invalid_locations"))

        except Exception as e:
            st.error(f"Error communicating with backend: {e}")
