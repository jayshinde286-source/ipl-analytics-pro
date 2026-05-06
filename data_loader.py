import pandas as pd
import os
import streamlit as st

@st.cache_data
def load_data():
    """
    Loads and preprocesses the matches and deliveries datasets.
    This dataset represents publicly available cricket data and forms the 
    foundation for the derived research dataset.
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    matches_path = os.path.join(current_dir, "data", "matches.csv")
    deliveries_path = os.path.join(current_dir, "data", "deliveries.csv")
    
    try:
        matches = pd.read_csv(matches_path)
        deliveries = pd.read_csv(deliveries_path)
    except FileNotFoundError:
        st.error("Error: matches.csv or deliveries.csv not found in the data directory.")
        return pd.DataFrame(), pd.DataFrame()
    
    # Standardizing team names for consistency
    team_name_mapping = {
        'Rising Pune Supergiant': 'Rising Pune Supergiants',
        'Delhi Daredevils': 'Delhi Capitals',
        'Kings XI Punjab': 'Punjab Kings',
        'Royal Challengers Bangalore': 'Royal Challengers Bengaluru',
        'Deccan Chargers': 'Sunrisers Hyderabad'
    }
    
    matches['team1'] = matches['team1'].replace(team_name_mapping)
    matches['team2'] = matches['team2'].replace(team_name_mapping)
    matches['toss_winner'] = matches['toss_winner'].replace(team_name_mapping)
    matches['winner'] = matches['winner'].replace(team_name_mapping)
    
    deliveries['batting_team'] = deliveries['batting_team'].replace(team_name_mapping)
    deliveries['bowling_team'] = deliveries['bowling_team'].replace(team_name_mapping)
    
    # Handle missing values
    matches['winner'] = matches['winner'].fillna('No Result')
    matches['city'] = matches['city'].fillna('Unknown')
    
    # Remove duplicates
    matches.drop_duplicates(inplace=True)
    deliveries.drop_duplicates(inplace=True)
    
    return matches, deliveries
