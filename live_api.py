import requests
import streamlit as st
import json
import os
import time

def get_api_key():
    """Securely fetch the CricAPI key from Streamlit secrets."""
    try:
        return st.secrets["CRIC_API_KEY"]
    except KeyError:
        return None

def get_fallback_data():
    """Loads fallback data from api_response.json"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    fallback_path = os.path.join(current_dir, "api_response.json")
    try:
        with open(fallback_path, 'r') as f:
            data = json.load(f)
            return data.get("data", [])
    except Exception as e:
        st.warning(f"Failed to load fallback data: {e}")
        return []

def get_live_data(retries=2, timeout=3):
    """
    Fetches raw live match data from CricAPI.
    Implements retry logic, strict timeout (3s), and fallback to api_response.json.
    """
    api_key = get_api_key()
    if not api_key:
        st.warning("CRIC_API_KEY not found. Using fallback data.")
        return get_fallback_data()
        
    url = f"https://api.cricapi.com/v1/currentMatches?apikey={api_key}&offset=0"
    
    for attempt in range(retries):
        try:
            response = requests.get(url, timeout=timeout)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "success":
                    return data.get("data", [])
                else:
                    st.warning(f"API Error: {data.get('reason', 'Unknown reason')}")
                    return get_fallback_data()
            else:
                st.warning(f"Failed to fetch live data (HTTP {response.status_code}). Retrying...")
                time.sleep(1)
                
        except requests.exceptions.Timeout:
            if attempt == retries - 1:
                st.warning(f"Live API timed out after {timeout} seconds. Using fallback data.")
                return get_fallback_data()
            time.sleep(1)
        except requests.exceptions.RequestException as e:
            if attempt == retries - 1:
                st.warning(f"Network error: {e}. Using fallback data.")
                return get_fallback_data()
            time.sleep(1)
        except Exception as e:
            st.error(f"Unexpected error: {e}")
            return get_fallback_data()
            
    return get_fallback_data()

def get_ipl_match(matches):
    """
    Strictly filters for IPL matches and selects the highest priority active match.
    """
    if not matches:
        return None
        
    ipl_matches = []
    for m in matches:
        name = m.get("name", "").lower()
        series = m.get("series_id", "")
        
        if isinstance(series, dict):
            series_name = series.get("name", "").lower()
        else:
            series_name = str(series).lower()
            
        if "ipl" in name or "indian premier league" in name or "ipl" in series_name or "indian premier league" in series_name:
            ipl_matches.append(m)
            
    if not ipl_matches:
        return None
        
    # Priority sorting
    live_matches = [m for m in ipl_matches if m.get("matchStarted") and not m.get("matchEnded")]
    upcoming_matches = [m for m in ipl_matches if not m.get("matchStarted")]
    completed_matches = [m for m in ipl_matches if m.get("matchEnded")]
    
    if live_matches: return live_matches[0]
    if upcoming_matches: return upcoming_matches[0]
    if completed_matches: return completed_matches[0]
        
    return ipl_matches[0]

def extract_score(match_dict):
    """
    Extracts team names, runs, wickets, overs, and status.
    Uses extremely safe parsing with .get() and type checking to avoid crashes.
    """
    name = match_dict.get("name", "Unknown Match")
    teams = match_dict.get("teams", ["Team 1", "Team 2"])
    
    if not isinstance(teams, list):
        teams = ["Team 1", "Team 2"]
        
    team1 = teams[0] if len(teams) > 0 else "Team 1"
    team2 = teams[1] if len(teams) > 1 else "Team 2"
    
    score_data = match_dict.get("score", [])
    if not isinstance(score_data, list):
        score_data = []
        
    api_status = str(match_dict.get("status", "")).lower()
    
    match_started = match_dict.get("matchStarted", False)
    match_ended = match_dict.get("matchEnded", False)
    
    if match_ended or "won by" in api_status:
        state = "Completed"
    elif not match_started:
        state = "Upcoming"
    elif "innings break" in api_status or "break" in api_status:
        state = "Break"
    else:
        state = "Live"
    
    runs, wickets, overs = 0, 0, 0.0
    score_text = "Waiting for live update..."
    
    if len(score_data) == 0:
        if state == "Upcoming":
            score_text = "Match not started yet"
        else:
            score_text = "Score not available yet"
    else:
        if len(score_data) >= 1:
            inn1 = score_data[0]
            if not isinstance(inn1, dict):
                inn1 = {}
            r1 = inn1.get("r", 0)
            w1 = inn1.get("w", 0)
            o1 = inn1.get("o", 0.0)
            
            if r1 == 0 and o1 == 0 and state == "Upcoming":
                score_text = "Match not started yet"
            else:
                score_text = f"{r1}/{w1} ({o1} Ov)"
                runs, wickets, overs = r1, w1, o1
                
        if len(score_data) >= 2:
            inn2 = score_data[1]
            if not isinstance(inn2, dict):
                inn2 = {}
            r2 = inn2.get("r", 0)
            w2 = inn2.get("w", 0)
            o2 = inn2.get("o", 0.0)
            
            if not (r2 == 0 and o2 == 0 and state == "Break"):
                score_text = f"{r1}/{w1} ({o1} Ov)  |  {r2}/{w2} ({o2} Ov)"
                runs, wickets, overs = r2, w2, o2
                
    return {
        "team1": team1,
        "team2": team2,
        "runs": runs,
        "wickets": wickets,
        "overs": overs,
        "score_text": score_text,
        "status_text": match_dict.get("status", "Status Unavailable"),
        "state": state
    }
