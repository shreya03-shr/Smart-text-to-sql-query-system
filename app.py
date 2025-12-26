# app.py
import streamlit as st
from pipeline import answer_question

st.set_page_config(page_title="Smart Text-to-SQL", layout="wide")
st.title("Smart Text-to-SQL")

q = st.text_area("Ask a question about the database", height=120, value="List customers and their total number of orders, ordered by total desc")

if st.button("Run"):
    with st.spinner("Generating SQL and executing..."):
        try:
            res = answer_question(q)
            st.subheader("Generated SQL")
            st.code(res["sql"])
            st.subheader("Results (first rows)")
            import pandas as pd
            df = pd.DataFrame(res["rows"], columns=res["cols"])
            st.dataframe(df)
            st.subheader("Explanation")
            st.write(res["explanation"])
        except Exception as e:
            st.error(str(e))