import pandas as pd
import numpy as np
import random

def generate_playing_xi(team_name):
    names = [
        f"{team_name} Opener 1 (C)",
        f"{team_name} Opener 2",
        f"{team_name} Top Order 3",
        f"{team_name} Middle Order 4",
        f"{team_name} Middle Order 5 (WK)",
        f"{team_name} All-Rounder 6",
        f"{team_name} All-Rounder 7 (VC)",
        f"{team_name} Spinner 8",
        f"{team_name} Pacer 9",
        f"{team_name} Pacer 10",
        f"{team_name} Pacer 11"
    ]
    return names

def generate_batting_card(team_name, total_runs, wickets):
    players = generate_playing_xi(team_name)
    batters = []
    
    runs_left = total_runs
    balls_total = 120 # Assuming 20 overs max
    balls_left = balls_total
    
    num_batted = min(wickets + 2, 11)
    
    for i in range(num_batted):
        if i == num_batted - 1 and runs_left > 0:
            runs = runs_left
            balls = min(balls_left, int(runs / 1.5) + random.randint(1, 5))
        elif i == num_batted - 2 and runs_left > 0:
            runs = int(runs_left * random.uniform(0.3, 0.7))
            balls = min(balls_left, int(runs / random.uniform(1.0, 2.0)))
        else:
            if runs_left <= 0:
                runs = 0
                balls = random.randint(1, 5)
            else:
                runs = int(runs_left * random.uniform(0.1, 0.3))
                runs = min(runs, runs_left)
                balls = max(1, int(runs / random.uniform(0.8, 1.8)))
                
        runs_left -= runs
        balls_left -= balls
        
        fours = runs // random.randint(6, 12) if runs > 4 else 0
        sixes = (runs - (fours * 4)) // random.randint(8, 15) if runs > 6 else 0
        
        sr = (runs / balls * 100) if balls > 0 else 0
        
        if i < wickets:
            dismissal = random.choice(["c Fielder b Bowler", "b Bowler", "lbw b Bowler", "run out"])
        else:
            dismissal = "not out"
            
        batters.append({
            "Batter": players[i],
            "R": runs,
            "B": balls,
            "4s": fours,
            "6s": sixes,
            "SR": round(sr, 2),
            "Dismissal": dismissal
        })
        
    return pd.DataFrame(batters)

def generate_bowling_card(team_name, overs, runs_conceded, wickets_taken):
    players = generate_playing_xi(team_name)
    bowlers = players[6:11] # Last 5 players are bowlers usually
    
    bowling_data = []
    overs_left = overs
    runs_left = runs_conceded
    wickets_left = wickets_taken
    
    for i, bowler in enumerate(bowlers):
        if i == len(bowlers) - 1:
            o = round(overs_left, 1)
            r = runs_left
            w = wickets_left
        else:
            max_o = min(4.0, overs_left)
            o = random.choice([1.0, 2.0, 3.0, 4.0]) if max_o >= 4.0 else max_o
            o = min(o, overs_left)
            r = int(runs_left * (o / max(1, overs)))
            w = min(wickets_left, random.randint(0, 3))
            
        overs_left -= o
        runs_left -= r
        wickets_left -= w
        
        maidens = 1 if r < 10 and o > 2 and random.random() > 0.8 else 0
        eco = (r / o) if o > 0 else 0
        dots = int((o * 6) * random.uniform(0.2, 0.5))
        
        bowling_data.append({
            "Bowler": bowler,
            "O": o,
            "M": maidens,
            "R": r,
            "W": w,
            "ECON": round(eco, 2),
            "0s": dots
        })
        
    return pd.DataFrame(bowling_data)

def generate_commentary(overs):
    events = []
    current_over = overs
    
    comments = [
        "FOUR! Beautiful cover drive piercing the gap.",
        "SIX! Massive hit over long-on. That went out of the stadium!",
        "WICKET! Clean bowled. The middle stump is out of the ground.",
        "1 run, pushed to single down to long-off.",
        "Dot ball. Excellent yorker right at the toes.",
        "Wide! Slipped down the leg side.",
        "SIX! Slog sweep over deep mid-wicket.",
        "WICKET! Caught at slip. Big breakthrough!"
    ]
    
    num_balls = min(15, int(overs * 6))
    for i in range(num_balls):
        ball_val = round(current_over - (i * 0.1), 1)
        if ball_val % 1 > 0.5:
            ball_val = int(ball_val) - 0.4
        
        events.append({
            "Over": f"{ball_val:.1f}",
            "Commentary": random.choice(comments)
        })
        
    return events

def generate_worm_data(team1, team2, runs1, runs2, overs):
    t1_runs = [0]
    t2_runs = [0]
    
    curr1, curr2 = 0, 0
    for o in range(1, int(overs) + 2):
        curr1 += random.randint(4, 12)
        curr2 += random.randint(4, 12)
        t1_runs.append(min(curr1, runs1) if o == int(overs)+1 else curr1)
        t2_runs.append(min(curr2, runs2) if o == int(overs)+1 else curr2)
        
    df = pd.DataFrame({
        "Over": list(range(0, int(overs) + 2)),
        team1: t1_runs,
        team2: t2_runs
    })
    return df

def generate_run_rate_data(team1, team2, overs):
    df = pd.DataFrame({
        "Over": list(range(1, int(overs) + 1)),
        team1: [random.randint(2, 15) for _ in range(int(overs))],
        team2: [random.randint(2, 15) for _ in range(int(overs))]
    })
    return df

def generate_ai_insights(team1, team2, winner=None):
    insights = [
        f"The middle overs (7-15) changed the momentum significantly for {winner if winner else team1}.",
        f"Death over bowling (16-20) by {winner if winner else team1} proved decisive in containing the score.",
        f"{team2} struggled against spin during the powerplay.",
        "Partnerships in the top order laid a strong foundation.",
        "High dot-ball percentage in the powerplay increased the required run rate."
    ]
    return random.sample(insights, 3)

def generate_team_analytics(team):
    return {
        "Win Percentage": f"{random.randint(45, 65)}%",
        "Highest Score": f"{random.randint(200, 240)}",
        "Lowest Score": f"{random.randint(60, 100)}",
        "Toss Win Impact": f"{random.randint(50, 70)}% wins",
        "Home Venue Win Rate": f"{random.randint(55, 75)}%"
    }
