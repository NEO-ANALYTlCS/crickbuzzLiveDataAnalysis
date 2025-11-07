import requests
import os
from dotenv import load_dotenv
from utils.db_connection import SessionLocal
from models import Match, Team, Venue
import pandas as pd

load_dotenv()

CRICBUZZ_BASE = os.getenv("CRICBUZZ_API_BASE", "https://crickbuzz-official-apis.p.rapidapi.com")
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = os.getenv("RAPIDAPI_HOST", "crickbuzz-official-apis.p.rapidapi.com")

def fetch_live_matches():
    url = f"{CRICBUZZ_BASE}/matches/live"
    headers = {"X-RapidAPI-Key": RAPIDAPI_KEY, "X-RapidAPI-Host": RAPIDAPI_HOST}
    r = requests.get(url, headers=headers, timeout=10)
    r.raise_for_status()
    return r.json().get("typeMatches", [])

def flatten_match_json(match_info):
    team1 = match_info.get("team1", {})
    team2 = match_info.get("team2", {})
    venue = match_info.get("venueInfo", {})
    return {
        "match_uid": str(match_info.get("matchId")),
        "series_id": str(match_info.get("seriesId")),
        "series_name": match_info.get("seriesName"),
        "description": match_info.get("matchDesc"),
        "format": match_info.get("matchFormat"),
        "start_date": pd.to_datetime(int(match_info.get("startDate", 0)), unit="ms"),
        "end_date": pd.to_datetime(int(match_info.get("endDate", 0)), unit="ms"),
        "state": match_info.get("state"),
        "status": match_info.get("status"),
        "team1_name": team1.get("teamName"),
        "team2_name": team2.get("teamName"),
        "venue_ground": venue.get("ground"),
        "city": venue.get("city"),
        "timezone": venue.get("timezone"),
        "latitude": venue.get("latitude"),
        "longitude": venue.get("longitude"),
    }

def store_matches(flat_matches):
    with SessionLocal() as session:
        saved, updated = 0, 0
        for m in flat_matches:
            existing = session.query(Match).filter_by(match_uid=m["match_uid"]).first()

            # Teams
            t1 = session.query(Team).filter_by(name=m["team1_name"]).first()
            if not t1 and m["team1_name"]:
                t1 = Team(name=m["team1_name"])
                session.add(t1)
                session.flush()

            t2 = session.query(Team).filter_by(name=m["team2_name"]).first()
            if not t2 and m["team2_name"]:
                t2 = Team(name=m["team2_name"])
                session.add(t2)
                session.flush()

            # Venue
            v = session.query(Venue).filter_by(ground=m["venue_ground"]).first()
            if not v and m["venue_ground"]:
                v = Venue(
                    ground=m["venue_ground"],
                    city=m["city"],
                    timezone=m["timezone"],
                    latitude=float(m["latitude"]) if m["latitude"] else None,
                    longitude=float(m["longitude"]) if m["longitude"] else None,
                )
                session.add(v)
                session.flush()

            if existing:
                # Update existing
                existing.series_id = m["series_id"]
                existing.series_name = m["series_name"]
                existing.description = m["description"]
                existing.format = m["format"]
                existing.start_date = m["start_date"]
                existing.end_date = m["end_date"]
                existing.state = m["state"]
                existing.status = m["status"]
                existing.team1_id = t1.id if t1 else None
                existing.team2_id = t2.id if t2 else None
                existing.venue_id = v.id if v else None
                updated += 1
            else:
                # Insert new
                new_match = Match(
                    match_uid=m["match_uid"],
                    series_id=m["series_id"],
                    series_name=m["series_name"],
                    description=m["description"],
                    format=m["format"],
                    start_date=m["start_date"],
                    end_date=m["end_date"],
                    state=m["state"],
                    status=m["status"],
                    team1_id=t1.id if t1 else None,
                    team2_id=t2.id if t2 else None,
                    venue_id=v.id if v else None,
                )
                session.add(new_match)
                saved += 1

        session.commit()
        return saved, updated

def fetch_player_stats(player_id):
    """Fetch detailed stats for a specific player"""
    url = f"{CRICBUZZ_BASE}/stats/v1/player/6635"
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": RAPIDAPI_HOST
    }
    params = {"id": player_id}
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching player stats: {e}")
        return None

def search_players(query):
    """Search for players by name"""
    url = f"{CRICBUZZ_BASE}/stats/v1/player/search"
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": RAPIDAPI_HOST
    }
    params = {"query": query}
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        return response.json().get("player", [])
    except requests.exceptions.RequestException as e:
        print(f"Error searching players: {e}")
        return []

def fetch_and_store_live_matches():
    try:
        matches = fetch_live_matches()
        flat_matches = []
        for match_type in matches:
            for match in match_type.get("seriesMatches", []):
                for series in match.get("seriesAdWrapper", {}).get("matches", []):
                    flat_matches.append(flatten_match_json(series))
        return store_matches(flat_matches)
    except Exception as e:
        print(f"Error fetching live matches: {e}")
        return 0, 0

def fetch_and_store_live_matches_original():
    type_matches = fetch_live_matches()
    flat_matches = []
    for type_match in type_matches:
        for series_wrapper in type_match.get("seriesMatches", []):
            series = series_wrapper.get("seriesAdWrapper", {})
            for m in series.get("matches", []):
                match_info = m.get("matchInfo", {})
                if match_info:
                    flat_matches.append(flatten_match_json(match_info))

    if not flat_matches:
        print(" No matches found in API response.")
        return

    saved, updated = store_matches(flat_matches)
    print(f" {saved} matches inserted, {updated} matches updated.")
