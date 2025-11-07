import streamlit as st
import pandas as pd
from datetime import datetime
from utils.db_connection import SessionLocal
from utils.get_data import fetch_live_matches, flatten_match_json, store_matches

def format_match_status(match):
    """Format the match status with additional details"""
    status = match.get('status', '').upper()
    if 'INNINGS' in status:
        return f" {status}"
    elif 'WON' in status:
        return f" {status}"
    elif 'STUMPS' in status:
        return f" {status} - Day's Play"
    elif 'LUNCH' in status or 'TEA' in status:
        return f" {status}"
    return status

def display_scorecard(team, score_info):
    """Display team scorecard"""
    if not score_info:
        return "Yet to bat"
        
    score = score_info.get('score', '')
    wickets = score_info.get('wickets', '')
    overs = score_info.get('overs', '')
    
    if score and wickets is not None and overs:
        return f"{score}/{wickets} ({overs} ov)"
    elif score:
        return score
    return "Yet to bat"

def display_match_card(match):
    """Display a single match card"""
    team1 = match.get('team1', {})
    team2 = match.get('team2', {})
    
    # Match header with teams and status
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader(team1.get('teamName', 'TBC'))
    with col2:
        st.subheader(team2.get('teamName', 'TBC'))
    
    # Display scores
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown(f"**{display_scorecard(team1, team1.get('scoreInfo', {}))}**")
    with col2:
        st.markdown(f"**{display_scorecard(team2, team2.get('scoreInfo', {}))}**")
    
    # Match status and additional info
    st.markdown(f"**Status:** {format_match_status(match)}")
    
    # Match details
    venue = match.get('venueInfo', {})
    if venue:
        venue_text = f"{venue.get('ground', '')}, {venue.get('city', '')}"
        st.caption(f" {venue_text}")
    
    st.markdown("---")  # Divider between matches

def app():
    st.header(" Live Cricket Scores")
    
    # Auto-refresh every 30 seconds
    if 'last_refresh' not in st.session_state or st.button(" Refresh"):
        with st.spinner("Fetching live matches..."):
            matches = fetch_live_matches()
            
            if not matches:
                st.warning("No live matches found or there was an error fetching the data.")
                return
                
            flat_matches = []
            for match_type in matches:
                for series in match_type.get("seriesMatches", []):
                    for series_wrapper in series.get("seriesAdWrapper", {}).get("matches", []):
                        match_info = series_wrapper.get("matchInfo", {})
                        if match_info:
                            flat_matches.append(match_info)
            
            if flat_matches:
                display_live_matches(flat_matches)
                st.session_state.last_refresh = datetime.now()
            else:
                st.info("No live matches currently available.")
    
    # Show last refresh time if available
    if 'last_refresh' in st.session_state:
        st.caption(f"Last updated: {st.session_state.last_refresh.strftime('%Y-%m-%d %H:%M:%S')}")

def display_live_matches(matches):
    """Display all live matches in cards"""
    for match in matches:
        with st.container():
            display_match_card(match)
    
    # Add a button to save matches to DB
    if st.button(" Save matches to database"):
        flat_matches = []
        for match in matches:
            flat_matches.append({
                'match_uid': str(match.get('matchId')),
                'series_id': str(match.get('seriesId')),
                'series_name': match.get('seriesName'),
                'description': match.get('matchDesc'),
                'format': match.get('matchFormat'),
                'start_date': match.get('startDate'),
                'end_date': match.get('endDate'),
                'state': match.get('state'),
                'status': match.get('status'),
                'team1_name': match.get('team1', {}).get('teamName'),
                'team2_name': match.get('team2', {}).get('teamName'),
                'venue_ground': match.get('venueInfo', {}).get('ground'),
                'city': match.get('venueInfo', {}).get('city'),
                'timezone': match.get('venueInfo', {}).get('timezone'),
                'latitude': match.get('venueInfo', {}).get('latitude'),
                'longitude': match.get('venueInfo', {}).get('longitude')
            })
        
        saved, updated = store_matches(flat_matches)
        st.success(f" {saved} new matches inserted, {updated} matches updated.")
        st.balloons()

app()
