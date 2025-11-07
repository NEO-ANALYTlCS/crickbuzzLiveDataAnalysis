import streamlit as st

st.set_page_config(page_title="Cricbuzz LiveStats", layout="wide")

st.title("🏏 Cricbuzz LiveStats")
st.markdown("""
Use the left sidebar to navigate:
- Home
- Live Matches
- Top Player Stats
- SQL Queries & Analytics
- CRUD Operations
""")

st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Home", "Live Matches", "Top Player Stats", "SQL Queries", "CRUD Operations"])

if page == "Home":
    import pages.home as home
    home.app()
elif page == "Live Matches":
    import pages.live_matches as live
    live.app()
elif page == "Top Player Stats":
    import pages.top_stats as top
    top.app()
elif page == "SQL Queries":
    import pages.sql_queries as sq
    sq.app()
elif page == "CRUD Operations":
    import pages.crud_operations as crud
    crud.app()
