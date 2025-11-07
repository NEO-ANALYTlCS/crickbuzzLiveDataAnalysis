import streamlit as st
import pandas as pd
from utils.db_connection import SessionLocal
from utils.sql_queries_analysis import QUERIES
from sqlalchemy import text

SQL_PROMPTS = {
    "All Matches": """
        SELECT 
            m.id,
            m.series_name,
            m.description,
            m.format,
            m.start_date,
            m.end_date,
            m.state,
            m.status,
            t1.name AS team1,
            t2.name AS team2,
            v.ground AS venue
        FROM matches m
        LEFT JOIN teams t1 ON m.team1_id = t1.id
        LEFT JOIN teams t2 ON m.team2_id = t2.id
        LEFT JOIN venues v ON m.venue_id = v.id
        ORDER BY m.start_date DESC
        LIMIT 100;
    """,
    "Matches In Progress": """
        SELECT 
            m.id,
            m.series_name,
            m.description,
            m.format,
            m.start_date,
            m.end_date,
            m.state,
            m.status,
            t1.name AS team1,
            t2.name AS team2,
            v.ground AS venue
        FROM matches m
        LEFT JOIN teams t1 ON m.team1_id = t1.id
        LEFT JOIN teams t2 ON m.team2_id = t2.id
        LEFT JOIN venues v ON m.venue_id = v.id
        WHERE m.state = 'In Progress'
        ORDER BY m.start_date DESC;
    """,
    "Completed Matches (last 30 days)": """
        SELECT 
            m.id,
            m.series_name,
            m.description,
            m.format,
            m.start_date,
            m.end_date,
            m.state,
            m.status,
            t1.name AS team1,
            t2.name AS team2,
            v.ground AS venue
        FROM matches m
        LEFT JOIN teams t1 ON m.team1_id = t1.id
        LEFT JOIN teams t2 ON m.team2_id = t2.id
        LEFT JOIN venues v ON m.venue_id = v.id
        WHERE m.state = 'Complete' AND m.start_date >= now() - INTERVAL '30 days'
        ORDER BY m.start_date DESC;
    """,
    "Matches by Format (T20)": """
        SELECT 
            m.match_uid,
            m.series_name,
            m.description,
            m.format,
            m.start_date,
            m.state,
            t1.name AS team1,
            t2.name AS team2
        FROM matches m
        LEFT JOIN teams t1 ON m.team1_id = t1.id
        LEFT JOIN teams t2 ON m.team2_id = t2.id
        WHERE upper(m.format) = 'T20'
        ORDER BY m.start_date DESC;
    """
}

def app():
    st.header("SQL Queries & Analytics")
    
    # Create tabs for different query categories
    tab1, tab2 = st.tabs(["Basic Queries", "Advanced Analysis"])
    
    with tab1:
        q_choice = st.selectbox("Choose a query", list(SQL_PROMPTS.keys()))
        st.subheader("Query preview")
        st.code(SQL_PROMPTS[q_choice], language="sql")
        query_to_run = SQL_PROMPTS[q_choice]
    
    with tab2:
        analysis_choice = st.selectbox("Choose an analysis query", list(QUERIES.keys()))
        st.subheader("Query preview")
        st.code(QUERIES[analysis_choice], language="sql")
        query_to_run = QUERIES[analysis_choice]

    if st.button("Run Selected Query"):
        with st.spinner("Executing query..."):
            try:
                with SessionLocal() as session:
                    df = pd.read_sql_query(text(query_to_run), session.bind)
                if df.empty:
                    st.info("No results found.")
                else:
                    st.success(f"Found {len(df)} rows")
                    
                    # Display results with better formatting
                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True,
                        height=min(400, (len(df) + 1) * 35 + 3),
                        column_config={
                            col: st.column_config.NumberColumn(
                                format="%.2f"
                            ) for col in df.select_dtypes(include=['float64']).columns
                        }
                    )
                    
                    # Add download button for the results
                    csv = df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="Download results as CSV",
                        data=csv,
                        file_name=f"query_results_{q_choice.lower().replace(' ', '_')}.csv",
                        mime='text/csv',
                    )
                    
            except Exception as e:
                st.error(f"Error executing query: {e}")
                st.exception(e)  # Show full traceback for debugging
