import pandas as pd
from backend import feature_engineering as fe

def generate_fantasy_team(deliveries_df):
    """
    Generates an All-Time Dream Fantasy XI based on historical player impact scores.
    Rules: 5 Batsmen, 4 Bowlers, 2 All-Rounders.
    Returns a dataframe of the team and identifies Captain/Vice-Captain.
    """
    batting_impact, bowling_impact = fe.get_player_impact_scores(deliveries_df)
    
    top_batsmen = batting_impact.sort_values(by='bat_impact', ascending=False)
    top_bowlers = bowling_impact.sort_values(by='bowl_impact', ascending=False)
    
    # Pick 2 All-rounders (Players who appear in both lists with high impact)
    all_rounders_df = pd.merge(top_batsmen, top_bowlers, left_on='batter', right_on='bowler')
    all_rounders_df['Role'] = 'All-Rounder'
    all_rounders_df['Impact'] = all_rounders_df['bat_impact'] + all_rounders_df['bowl_impact']
    all_rounders_df.rename(columns={'batter': 'Player'}, inplace=True)
    all_rounders = all_rounders_df.sort_values(by='Impact', ascending=False).head(2)
    
    ar_names = all_rounders['Player'].tolist()
    
    # Pick top 5 batsmen (excluding all-rounders)
    pure_batsmen = top_batsmen[~top_batsmen['batter'].isin(ar_names)].head(5).copy()
    pure_batsmen['Role'] = 'Batsman'
    pure_batsmen['Impact'] = pure_batsmen['bat_impact']
    pure_batsmen.rename(columns={'batter': 'Player'}, inplace=True)
    
    # Pick top 4 bowlers (excluding all-rounders)
    pure_bowlers = top_bowlers[~top_bowlers['bowler'].isin(ar_names)].head(4).copy()
    pure_bowlers['Role'] = 'Bowler'
    pure_bowlers['Impact'] = pure_bowlers['bowl_impact']
    pure_bowlers.rename(columns={'bowler': 'Player'}, inplace=True)
    
    # Combine
    fantasy_team = pd.concat([
        pure_batsmen[['Player', 'Role', 'Impact']], 
        pure_bowlers[['Player', 'Role', 'Impact']], 
        all_rounders[['Player', 'Role', 'Impact']]
    ])
    
    fantasy_team = fantasy_team.sort_values(by='Impact', ascending=False).reset_index(drop=True)
    
    # Assign C and VC
    captain = fantasy_team.iloc[0]['Player']
    vice_captain = fantasy_team.iloc[1]['Player']
    
    return fantasy_team, captain, vice_captain
