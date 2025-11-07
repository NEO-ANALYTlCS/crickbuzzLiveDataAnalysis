import streamlit as st
from utils.db_connection import init_db

def app():
    st.header("Project Overview")
    st.markdown("""
    **Cricbuzz LiveStats**: Real-time cricket analytics dashboard.
    - Tools: Python, Streamlit, SQLAlchemy, Pandas, Requests
    - Features: Live match updates, player stats, SQL analytics, CRUD
    """)
    if st.button("Initialize local DB schema"):
        init_db()
        st.success("Database initialized (tables created).")
