import streamlit as st
import pandas as pd
import requests

st.title("📦 Procurement Hub")

uploaded_file = st.file_uploader("Upload Tender/Procurement CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.subheader("Preview")
    st.dataframe(df.head())

    if st.button("Analyze Procurement"):
        try:
            response = requests.post(
                "http://127.0.0.1:8000/procurement/analyze",
                json=df.to_dict(orient="records")
            )
            result = response.json()

            st.success("Procurement analysis complete!")

            st.subheader("Overpriced Bids")
            st.dataframe(result.get("overpriced"))

            st.subheader("Unqualified Vendors")
            st.dataframe(result.get("unqualified"))

            st.subheader("Missing Documents")
            st.dataframe(result.get("missing_docs"))

        except Exception as e:
            st.error(f"Error contacting backend: {e}")
