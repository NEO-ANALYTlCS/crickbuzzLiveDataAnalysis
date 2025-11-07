import streamlit as st
import pandas as pd
from utils.db_connection import SessionLocal
from sqlalchemy import text
from utils.get_data import search_players, fetch_player_stats

def format_stat(value, default='N/A'):
    """Helper to format statistics, handling None values"""
    return value if value is not None else default

def display_batting_stats(stats, format_type):
    """Display batting statistics for a specific format"""
    if not stats:
        st.info(f"No {format_type} batting stats available")
        return
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Matches", format_stat(stats.get('matches')))
        st.metric("Innings", format_stat(stats.get('innings')))
        st.metric("Runs", format_stat(stats.get('runs')))
        st.metric("Highest", format_stat(stats.get('highestScore')))
    with col2:
        st.metric("Average", format_stat(stats.get('average')))
        st.metric("Strike Rate", format_stat(stats.get('strikeRate')))
        st.metric("50s", format_stat(stats.get('fifties')))
        st.metric("100s", format_stat(stats.get('hundreds')))

def display_bowling_stats(stats, format_type):
    """Display bowling statistics for a specific format"""
    if not stats:
        st.info(f"No {format_type} bowling stats available")
        return
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Matches", format_stat(stats.get('matches')))
        st.metric("Innings", format_stat(stats.get('innings')))
        st.metric("Wickets", format_stat(stats.get('wickets')))
        st.metric("Best Bowling", format_stat(stats.get('bestBowling')))
    with col2:
        st.metric("Average", format_stat(stats.get('average')))
        st.metric("Economy", format_stat(stats.get('economy')))
        st.metric("Strike Rate", format_stat(stats.get('strikeRate')))
        st.metric("5W Hauls", format_stat(stats.get('fiveWicketsHaul')))

def display_player_stats(player_data):
    """Display detailed player statistics"""
    if not player_data:
        st.error("No player data available")
        return
    
    player_info = player_data.get('player', {})
    
    # Basic Info
    st.subheader(player_info.get('fullName', 'Player'))
    
    # Tabs for different stats
    tab1, tab2, tab3 = st.tabs(["Overview", "Batting", "Bowling"])
    
    with tab1:
        col1, col2 = st.columns([1, 2])
        with col1:
            # Display player image if available
            image_url = player_info.get('image')
            if image_url:
                st.image(image_url, width=200)
            else:
                st.image("https://via.placeholder.com/200x200?text=No+Image", width=200)
        
        with col2:
            st.markdown(f"""
                ### {player_info.get('fullName', 'N/A')}
                **Team:** {player_info.get('team', {}).get('name', 'N/A')}  
                **Role:** {player_info.get('playingRole', 'N/A')}  
                **Batting Style:** {player_info.get('battingStyle', 'N/A')}  
                **Bowling Style:** {player_info.get('bowlingStyle', 'N/A')}  
                **Age:** {player_info.get('currentAge', 'N/A')}  
                **Born:** {player_info.get('born', 'N/A')}  
                **Major Teams:** {', '.join(player_info.get('majorTeams', [])) or 'N/A'}
            """)
    
    with tab2:
        st.subheader("Batting Statistics")
        
        # Tabs for different formats
        format_tabs = st.tabs(["Test", "ODI", "T20I", "T20", "List A", "First Class"])
        
        # Get all batting stats
        batting_stats = player_data.get('battingStats', {})
        
        with format_tabs[0]:  # Test
            display_batting_stats(batting_stats.get('test'), "Test")
        with format_tabs[1]:  # ODI
            display_batting_stats(batting_stats.get('odi'), "ODI")
        with format_tabs[2]:  # T20I
            display_batting_stats(batting_stats.get('t20i'), "T20I")
        with format_tabs[3]:  # T20
            display_batting_stats(batting_stats.get('t20'), "T20")
        with format_tabs[4]:  # List A
            display_batting_stats(batting_stats.get('listA'), "List A")
        with format_tabs[5]:  # First Class
            display_batting_stats(batting_stats.get('firstClass'), "First Class")
    
    with tab3:
        st.subheader("Bowling Statistics")
        
        # Tabs for different formats
        format_tabs = st.tabs(["Test", "ODI", "T20I", "T20", "List A", "First Class"])
        
        # Get all bowling stats
        bowling_stats = player_data.get('bowlingStats', {})
        
        with format_tabs[0]:  # Test
            display_bowling_stats(bowling_stats.get('test'), "Test")
        with format_tabs[1]:  # ODI
            display_bowling_stats(bowling_stats.get('odi'), "ODI")
        with format_tabs[2]:  # T20I
            display_bowling_stats(bowling_stats.get('t20i'), "T20I")
        with format_tabs[3]:  # T20
            display_bowling_stats(bowling_stats.get('t20'), "T20")
        with format_tabs[4]:  # List A
            display_bowling_stats(bowling_stats.get('listA'), "List A")
        with format_tabs[5]:  # First Class
            display_bowling_stats(bowling_stats.get('firstClass'), "First Class")

def app():
    st.header("Player Statistics")
    
    # Player Search
    search_query = st.text_input("Search for a player:", "")
    
    if search_query:
        with st.spinner(f"Searching for {search_query}..."):
            players = search_players(search_query)
            
            if players:
                selected_player = st.selectbox(
                    "Select a player:",
                    [f"{p.get('name', '')} ({p.get('teamName', 'N/A')})" for p in players],
                    index=0
                )
                
                if selected_player:
                    player_id = next((p['id'] for p in players if f"{p['name']} ({p['teamName']})" == selected_player), None)
                    if player_id:
                        with st.spinner("Fetching player details..."):
                            player_data = fetch_player_stats(player_id)
                            display_player_stats(player_data)
            else:
                st.warning("No players found. Try a different search term.")
    
    # Top Performers Section
    st.header("Top Performers")
    tab1, tab2 = st.tabs(["Batting Leaders", "Bowling Leaders"])
    
    with SessionLocal() as session:
        # Batting Leaders
        with tab1:
            try:
                q = """
                SELECT p.full_name,
                       SUM(b.runs) AS total_runs,
                       COUNT(b.id) AS innings,
                       ROUND(AVG(b.strike_rate)::numeric, 2) AS avg_strike_rate
                FROM players p
                JOIN batting_stats b ON p.id = b.player_id
                GROUP BY p.id
                ORDER BY total_runs DESC
                LIMIT 20;
                """
                df_bat = pd.read_sql_query(text(q), session.bind)
                if df_bat.empty:
                    st.info("No batting stats available.")
                else:
                    st.dataframe(df_bat)
                    st.download_button("Download Batting Stats", 
                                     df_bat.to_csv(index=False), 
                                     file_name="batting_leaders.csv", 
                                     mime="text/csv")
            except Exception as e:
                st.error(f"Failed to fetch batting leaders: {e}")
        
        # Bowling Leaders
        with tab2:
            try:
                q = """
                SELECT p.full_name,
                       SUM(bs.wickets) AS total_wickets,
                       ROUND(AVG(bs.economy)::numeric, 2) AS avg_economy,
                       COUNT(bs.id) AS matches
                FROM players p
                JOIN bowling_stats bs ON p.id = bs.player_id
                GROUP BY p.id
                ORDER BY total_wickets DESC
                LIMIT 20;
                """
                df_bowl = pd.read_sql_query(text(q), session.bind)
                if df_bowl.empty:
                    st.info("No bowling stats available.")
                else:
                    st.dataframe(df_bowl)
                    st.download_button("Download Bowling Stats", 
                                     df_bowl.to_csv(index=False), 
                                     file_name="bowling_leaders.csv", 
                                     mime="text/csv")
            except Exception as e:
                st.error(f"Failed to fetch bowling leaders: {e}")
