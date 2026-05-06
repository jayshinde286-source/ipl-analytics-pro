import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder

def create_prematch_dataset(matches_df):
    """
    Prepares dataset for pre-match winner prediction.
    Target: winner
    Features: team1, team2, toss_winner, venue
    """
    df = matches_df[['team1', 'team2', 'toss_winner', 'venue', 'winner']].copy()
    
    # Drop rows where winner is missing or "No Result"
    df = df[df['winner'].notna()]
    df = df[df['winner'] != 'No Result']
    
    # Drop rows with NaN in features
    df = df.dropna(subset=['team1', 'team2', 'toss_winner', 'venue'])
    
    return df

def encode_features(df):
    """
    Encodes categorical variables for machine learning models using LabelEncoder.
    """
    df_encoded = df.copy()
    encoders = {}
    
    categorical_cols = ['team1', 'team2', 'toss_winner', 'venue', 'winner']
    
    for col in categorical_cols:
        le = LabelEncoder()
        df_encoded[col] = le.fit_transform(df_encoded[col])
        encoders[col] = le
        
    return df_encoded, encoders

def get_player_impact_scores(deliveries_df):
    """
    Calculates scientifically defined impact scores.
    Bowler Impact = (wickets * 25) + (dot_balls * 1.5) + (maidens * 10) - (economy * 5)
    """
    # Batting
    batting = deliveries_df.groupby('batter').agg({'batsman_runs': 'sum', 'ball': 'count'}).reset_index()
    batting['strike_rate'] = (batting['batsman_runs'] / batting['ball']) * 100
    batting['bat_impact'] = batting['batsman_runs'] + (batting['strike_rate'] / 10)
    
    # Bowling
    # 1. Wickets where dismissal_kind is NOT NULL
    deliveries_df['is_wicket_exact'] = deliveries_df['dismissal_kind'].notnull().astype(int)
    
    # 2. Count dot balls where total_runs == 0
    deliveries_df['is_dot_ball'] = (deliveries_df['total_runs'] == 0).astype(int)
    
    # 3. Maidens per match_id + over where total_runs == 0
    over_runs = deliveries_df.groupby(['match_id', 'inning', 'over', 'bowler'])['total_runs'].sum().reset_index()
    over_runs['is_maiden'] = (over_runs['total_runs'] == 0).astype(int)
    maidens = over_runs.groupby('bowler')['is_maiden'].sum().reset_index(name='maidens')
    
    # Aggregate stats per bowler
    bowling = deliveries_df.groupby('bowler').agg({
        'is_wicket_exact': 'sum',
        'is_dot_ball': 'sum',
        'total_runs': 'sum',
        'ball': 'count'
    }).reset_index()
    
    # Merge maidens
    bowling = bowling.merge(maidens, on='bowler', how='left')
    
    # 4. Compute economy = (runs / balls) * 6
    # Prevent division by zero
    bowling['ball_safe'] = bowling['ball'].replace(0, 1)
    bowling['economy'] = (bowling['total_runs'] / bowling['ball_safe']) * 6
    
    # 5. Merge all into single dataframe (already aggregated into bowling)
    # 6. Handle NaN using fillna(0)
    bowling = bowling.fillna(0)
    
    # Formula: impact = (wickets * 25) + (dot_balls * 1.5) + (maidens * 10) - (economy * 5)
    bowling['bowl_impact'] = (bowling['is_wicket_exact'] * 25) + (bowling['is_dot_ball'] * 1.5) + (bowling['maidens'] * 10) - (bowling['economy'] * 5)
    
    # 7. Sort descending by impact
    bowling = bowling.sort_values(by='bowl_impact', ascending=False)
    batting = batting.sort_values(by='bat_impact', ascending=False).fillna(0)
    
    return batting, bowling
