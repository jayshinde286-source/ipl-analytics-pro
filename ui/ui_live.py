import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

def render_hero_match_card(match_data):
    """Premium Match Header"""
    if not match_data:
        st.error("Invalid match data provided to UI.")
        return
        
    team1 = match_data.get('team1', 'Team 1')
    team2 = match_data.get('team2', 'Team 2')
    score_text = match_data.get('score_text', '')
    status_text = match_data.get('status_text', '')
    state = match_data.get('state', '')
    venue = match_data.get('venue', 'Unknown Stadium')
    toss = match_data.get('toss_winner', team1)
    
    if state == "Live":
        badge = "<span style='color: #ff4b4b; font-weight: 800; font-size: 1.2rem; animation: blink 1.5s infinite;'>🔴 LIVE</span>"
    elif state == "Break":
        badge = "<span style='color: #fca311; font-weight: 800; font-size: 1.2rem;'>☕ INNINGS BREAK</span>"
    elif state == "Upcoming":
        badge = "<span style='color: #a371f7; font-weight: 800; font-size: 1.2rem;'>⏳ UPCOMING</span>"
    else:
        badge = "<span style='color: #4caf50; font-weight: 800; font-size: 1.2rem;'>🏁 COMPLETED</span>"
    
    st.markdown(f"""
    <style>
    @keyframes blink {{
        0% {{ opacity: 1; }}
        50% {{ opacity: 0.3; }}
        100% {{ opacity: 1; }}
    }}
    .hero-match-card {{
        background: linear-gradient(135deg, rgba(15, 32, 39, 0.8) 0%, rgba(32, 58, 67, 0.8) 50%, rgba(44, 83, 100, 0.8) 100%);
        backdrop-filter: blur(15px);
        -webkit-backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        margin: 1rem 0 2rem 0;
    }}
    .hero-teams {{
        font-size: 2.2rem;
        font-weight: 800;
        color: #ffffff;
        margin: 0.5rem 0;
    }}
    .hero-score {{
        font-size: 3.5rem;
        font-weight: 900;
        background: -webkit-linear-gradient(to right, #00f2fe, #4facfe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0.5rem 0;
    }}
    .match-meta {{
        color: #b0bec5;
        font-size: 1rem;
        margin: 0.5rem 0;
    }}
    .status-pill {{
        display: inline-block;
        background: rgba(0,0,0,0.3);
        padding: 0.5rem 1.5rem;
        border-radius: 20px;
        color: #e0e0e0;
        font-weight: 600;
        margin-top: 1rem;
        border: 1px solid rgba(255,255,255,0.05);
    }}
    </style>
    <div class="hero-match-card">
        <div>{badge}</div>
        <div class="hero-teams">{team1} <span style="color:#607d8b; font-size:1.5rem;">vs</span> {team2}</div>
        <div class="match-meta">📍 {venue} | 🪙 Toss: {toss}</div>
        <div class="hero-score">🏏 {score_text}</div>
        <div class="status-pill">📊 {status_text}</div>
    </div>
    """, unsafe_allow_html=True)

def render_live_scoreboard(runs, wickets, overs, crr, rrr, target):
    st.markdown(f"""
    <div style="display:flex; justify-content:space-around; background:rgba(255,255,255,0.05); padding:1rem; border-radius:12px; margin-bottom:1.5rem; border:1px solid rgba(255,255,255,0.1);">
        <div style="text-align:center;">
            <div style="color:#8b949e; font-size:0.9rem;">CRR</div>
            <div style="font-size:1.5rem; font-weight:bold; color:#00f2fe;">{crr:.2f}</div>
        </div>
        <div style="text-align:center;">
            <div style="color:#8b949e; font-size:0.9rem;">REQ</div>
            <div style="font-size:1.5rem; font-weight:bold; color:#fca311;">{rrr:.2f}</div>
        </div>
        <div style="text-align:center;">
            <div style="color:#8b949e; font-size:0.9rem;">TARGET</div>
            <div style="font-size:1.5rem; font-weight:bold; color:#ffffff;">{target}</div>
        </div>
        <div style="text-align:center;">
            <div style="color:#8b949e; font-size:0.9rem;">OVERS</div>
            <div style="font-size:1.5rem; font-weight:bold; color:#ffffff;">{overs}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_full_scorecard(batting_df, bowling_df, team_name):
    st.markdown(f"### 🏏 {team_name} Batting")
    st.dataframe(batting_df, use_container_width=True, hide_index=True)
    st.markdown(f"### 🎯 Opponent Bowling")
    st.dataframe(bowling_df, use_container_width=True, hide_index=True)

def render_playing_xi(team1_xi, team2_xi, team1, team2):
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"### 🛡️ {team1} XI")
        for p in team1_xi:
            st.markdown(f"- {p}")
    with c2:
        st.markdown(f"### 🛡️ {team2} XI")
        for p in team2_xi:
            st.markdown(f"- {p}")

def render_player_of_match(player_name, team, reason):
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, rgba(255,215,0,0.1) 0%, rgba(255,165,0,0.1) 100%);
                border: 1px solid rgba(255,215,0,0.3); border-radius: 16px; padding: 1.5rem; text-align: center; margin-bottom: 2rem; box-shadow: 0 0 20px rgba(255,215,0,0.1);">
        <h2 style="color: #ffd700; margin-bottom:0.5rem;">🏆 Player of the Match</h2>
        <h3 style="color: #ffffff; margin:0;">{player_name} ({team})</h3>
        <p style="color: #e0e0e0; margin-top:0.5rem;"><i>{reason}</i></p>
    </div>
    """, unsafe_allow_html=True)

def render_ai_insights(insights_list):
    st.markdown("### 🧠 AI Match Insights")
    for i in insights_list:
        st.info(f"💡 {i}")

def render_commentary(events):
    st.markdown("### 🎙️ Over-by-Over Commentary")
    for e in events:
        st.markdown(f"""
        <div style="border-left: 3px solid #00f2fe; padding-left: 1rem; margin-bottom: 0.8rem; background:rgba(255,255,255,0.02); padding: 0.8rem; border-radius:4px;">
            <strong style="color: #4facfe;">Over {e['Over']}</strong>: {e['Commentary']}
        </div>
        """, unsafe_allow_html=True)

def render_graphs(worm_df, run_rate_df, team1, team2):
    st.markdown("#### 📈 Worm Graph (Cumulative Runs)")
    fig_worm = px.line(worm_df, x="Over", y=[team1, team2], color_discrete_sequence=["#00f2fe", "#fca311"])
    fig_worm.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", legend_title="Team")
    st.plotly_chart(fig_worm, use_container_width=True)
    
    st.markdown("#### 📊 Run Rate per Over")
    fig_rr = px.bar(run_rate_df, x="Over", y=[team1, team2], barmode="group", color_discrete_sequence=["#00f2fe", "#fca311"])
    fig_rr.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", legend_title="Team")
    st.plotly_chart(fig_rr, use_container_width=True)

def render_ai_prediction(win_prob, batting_team, bowling_team):
    """Renders textual AI prediction."""
    st.markdown("### 🔮 AI PREDICTION")
    
    percentage = win_prob * 100
    if percentage >= 60:
        pred_text = f"🟢 **{batting_team}** is highly likely to win ({percentage:.1f}%)."
    elif percentage <= 40:
        pred_text = f"🔴 **{bowling_team}** is highly likely to win ({(100-percentage):.1f}%)."
    else:
        pred_text = f"🟡 The match is evenly poised. Slight edge to **{batting_team if percentage > 50 else bowling_team}**."
        
    st.info(pred_text)

def render_fallback_ui():
    """Rendered when API fails or no IPL match is found."""
    st.markdown("""
    <div style="background: rgba(0,0,0,0.4); border: 1px solid rgba(255,255,255,0.1); border-radius: 16px; padding: 4rem; text-align: center; margin: 2rem 0;">
        <h1 style="color: #b0bec5; font-size: 2.5rem;">🏏 Live Data Temporarily Unavailable</h1>
        <p style="color: #8b949e; font-size: 1.2rem; margin-top: 1rem;">No active IPL matches found, or the feed is reconnecting.</p>
    </div>
    """, unsafe_allow_html=True)

def render_debug_panel(raw_data, extracted_features):
    with st.expander("🛠️ API Debug Panel (Dev Only)", expanded=False):
        st.subheader("Extracted Features")
        st.json(extracted_features)
        st.subheader("Raw JSON Feed")
        st.json(raw_data)
