import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import time
import random

# Import root modules
import data_loader
import feature_engineering as fe
import model as ml_model
import live_api
import mock_generators

# Existing UI modules
from ui import components, ui_live

# Set page config layout wide
st.set_page_config(page_title="IPL Analytics Pro", layout="wide", page_icon="🏏")

# ==============================================================================
# SAFE FRONTEND LAYOUT AND CSS
# ==============================================================================
SAFE_CSS = """
<style>
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(-45deg, #0f2027, #203a43, #2c5364);
        background-size: cover;
        color: #f8f9fa;
    }
    
    [data-testid="stSidebar"] {
        background: rgba(15, 20, 25, 0.95);
        border-right: 1px solid rgba(255,255,255,0.1);
    }
    
    .stButton>button {
        background: linear-gradient(135deg, #00c6ff 0%, #0072ff 100%);
        color: white !important;
        border: none;
        border-radius: 8px;
        font-weight: 700;
        transition: transform 0.2s ease;
    }
    .stButton>button:hover {
        transform: scale(1.02);
        background: linear-gradient(135deg, #0072ff 0%, #00c6ff 100%);
    }

    .safe-hero {
        background: linear-gradient(135deg, rgba(88,166,255,0.15) 0%, rgba(163,113,247,0.15) 100%);
        padding: 3rem 2rem;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 2rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
        overflow: hidden; 
    }
    .safe-hero h1 {
        font-size: 3rem;
        background: linear-gradient(to right, #00f2fe, #4facfe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        font-weight: 800;
    }
    .safe-hero p {
        font-size: 1.2rem;
        color: #e6edf3;
    }

    .banner-live {
        background: rgba(255, 75, 75, 0.15);
        border-left: 4px solid #ff4b4b;
        color: #ffb4b4;
        padding: 10px 15px;
        border-radius: 4px;
        margin-bottom: 20px;
        font-weight: bold;
    }
    .banner-historical {
        background: rgba(252, 163, 17, 0.15);
        border-left: 4px solid #fca311;
        color: #fce4b4;
        padding: 10px 15px;
        border-radius: 4px;
        margin-bottom: 20px;
        font-weight: bold;
    }
    
    .stMarkdown { margin-bottom: 10px; }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
        color: #e0e0e0;
    }
    .stTabs [aria-selected="true"] {
        color: #00f2fe !important;
        border-bottom: 2px solid #00f2fe !important;
    }
</style>
"""
st.markdown(SAFE_CSS, unsafe_allow_html=True)

def render_hero_safe(title, subtitle):
    st.markdown(f"""
    <div class="safe-hero">
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)

def render_banner_safe(is_live):
    if is_live:
        st.markdown('<div class="banner-live">🔴 Live match data from CricAPI</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="banner-historical">⚠️ Showing historical IPL data (2008–2024), not live match</div>', unsafe_allow_html=True)

import plotly.io as pio
pio.templates.default = "plotly_dark"

# -----------------------------------------------------------------------------
# LOAD DATA & TRAIN MODELS
# -----------------------------------------------------------------------------
@st.cache_resource
def initialize_system():
    matches, deliveries = data_loader.load_data()
    if matches.empty or deliveries.empty:
        return None, None, None, None, None
        
    df_prematch = fe.create_prematch_dataset(matches)
    df_encoded, encoders = fe.encode_features(df_prematch)
    
    m = ml_model.get_live_model()
    results, best_model_name = None, None
    if m is None:
        results, best_model_name, m = ml_model.train_and_evaluate_models(df_encoded)
    
    return matches, deliveries, m, encoders, results

try:
    with st.spinner("Initializing ML Models and Data..."):
        matches, deliveries, prematch_model, encoders, eval_results = initialize_system()
        if matches is None:
            st.error("Failed to load datasets. Ensure public cricket data is in 'data' directory.")
            st.stop()
except Exception as e:
    st.error(f"Error during initialization: {e}")
    st.stop()

# -----------------------------------------------------------------------------
# SIDEBAR NAVIGATION & SETTINGS
# -----------------------------------------------------------------------------
st.sidebar.title("🏏 IPL Pro")

nav_options = [
    "🏠 Match Center", 
    "📊 Team Analysis", 
    "🧠 Player Analytics", 
    "🔮 Model Evaluation",
    "📄 Research Methodology"
]
page = st.sidebar.radio("Navigation", nav_options)

st.sidebar.markdown("---")
st.sidebar.markdown("### ⚙️ Settings")

use_live_data = st.sidebar.toggle("🔴 Use Live Data (API)", value=False)
st.sidebar.caption("Toggle off to use historical data simulator.")
dev_mode = st.sidebar.checkbox("🛠️ Developer Mode", value=False)

if use_live_data and page == "🏠 Match Center":
    auto_refresh = st.sidebar.toggle("🔄 Auto Refresh", value=True)

# -----------------------------------------------------------------------------
# PAGE: Dashboard / Match Center
# -----------------------------------------------------------------------------
if page == "🏠 Match Center":
    render_banner_safe(use_live_data)
    
    match_data_combined = None
    
    if use_live_data:
        try:
            with st.spinner("Fetching live IPL data..."):
                raw_live_data = live_api.get_live_data()
                top_match_raw = live_api.get_ipl_match(raw_live_data)
                
                if not top_match_raw:
                    st.warning("Live data unavailable. Switched to historical simulation.")
                    use_live_data = False
                else:
                    try:
                        match_info = live_api.extract_score(top_match_raw)
                        match_data_combined = {**top_match_raw, **match_info}
                        st.caption(f"Last updated: {time.strftime('%Y-%m-%d %H:%M:%S')}")
                        
                        score_text = match_data_combined.get('score_text', '')
                        if not score_text or score_text in ["Score not available yet", "Waiting for live update..."]:
                            api_status_msg = "Partial Data"
                            api_status_color = "🟡"
                        else:
                            api_status_msg = "API Connected"
                            api_status_color = "🟢"
                            
                        st.markdown(f"**Live API Status:** {api_status_color} {api_status_msg}")
                        
                        if dev_mode:
                            st.write("DEBUG RAW MATCH DATA:")
                            st.write(match_data_combined)
                            
                    except Exception as parse_error:
                        st.warning(f"Live data parse error: {parse_error}. Switched to historical simulation.")
                        use_live_data = False
        except Exception as e:
            st.warning(f"Live API connection failed: {e}. Switched to historical simulation.")
            use_live_data = False
            
    if not use_live_data:
        # Auto Fallback to Historical Data
        sim_match = matches.iloc[-1]
        t1, t2 = sim_match['team1'], sim_match['team2']
        match_data_combined = {
            "team1": t1,
            "team2": t2,
            "score_text": "184/6 (20 Ov) | 185/2 (18.4 Ov)",
            "runs": 185,
            "wickets": 2,
            "overs": 18.4,
            "status_text": f"{t1} won by 8 wickets" if sim_match['winner'] == t1 else f"{t2} won by 8 wickets",
            "state": "Completed",
            "venue": sim_match['city'],
            "toss_winner": sim_match['toss_winner']
        }
    
    if match_data_combined:
        try:
            t1 = match_data_combined.get('team1', 'Team 1')
            t2 = match_data_combined.get('team2', 'Team 2')
            runs = match_data_combined.get('runs', 0)
            wickets = match_data_combined.get('wickets', 0)
            overs = match_data_combined.get('overs', 0.0)
            toss_winner = match_data_combined.get('toss_winner', t1)
            venue = match_data_combined.get('venue', 'Unknown Venue')
            
            # 1. Match Header
            ui_live.render_hero_match_card(match_data_combined)
            
            # Simulated Live Metrics
            crr = (runs / overs) if overs > 0 else 0
            rrr = 0 if match_data_combined.get('state') == "Completed" else max(0, ((200 - runs) / max(0.1, 20 - overs)))
            target = 200 # Dummy target for simulation
            
            # Main Match Center Tabs
            tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
                "🔴 Live Score", 
                "🏏 Scorecard", 
                "📈 Visuals", 
                "🎙️ Commentary", 
                "🧠 AI Insights", 
                "🛡️ Playing XI"
            ])
            
            with tab1:
                ui_live.render_live_scoreboard(runs, wickets, overs, crr, rrr, target)
                
                # Predict AI Winner
                predicted_winner, max_prob = ml_model.predict_prematch_winner(
                    prematch_model, encoders, t1, t2, toss_winner, venue
                )
                
                c1, c2 = st.columns([1, 1])
                with c1:
                    st.markdown(f"**Predicted Winner:** {predicted_winner}")
                    st.progress(float(max_prob))
                    st.caption(f"Confidence: {max_prob*100:.1f}%")
                with c2:
                    ui_live.render_ai_prediction(max_prob, predicted_winner, t2 if predicted_winner == t1 else t1)
                    
                if match_data_combined.get('state') == "Completed":
                    ui_live.render_player_of_match(f"{t1} Top Order 3", t1, "Match-winning knock of 85 off 42 balls")
                    
            with tab2:
                batting_df = mock_generators.generate_batting_card(t1, runs, wickets)
                bowling_df = mock_generators.generate_bowling_card(t2, overs, runs, wickets)
                ui_live.render_full_scorecard(batting_df, bowling_df, t1)
                
            with tab3:
                worm_df = mock_generators.generate_worm_data(t1, t2, runs, runs-15 if runs>15 else 0, overs)
                rr_df = mock_generators.generate_run_rate_data(t1, t2, overs)
                ui_live.render_graphs(worm_df, rr_df, t1, t2)
                
            with tab4:
                commentary = mock_generators.generate_commentary(overs)
                ui_live.render_commentary(commentary)
                
            with tab5:
                insights = mock_generators.generate_ai_insights(t1, t2, predicted_winner)
                ui_live.render_ai_insights(insights)
                
            with tab6:
                xi_t1 = mock_generators.generate_playing_xi(t1)
                xi_t2 = mock_generators.generate_playing_xi(t2)
                ui_live.render_playing_xi(xi_t1, xi_t2, t1, t2)

            if dev_mode and use_live_data:
                ui_live.render_debug_panel(top_match_raw, {"team1": t1, "team2": t2, "toss_winner": toss_winner, "venue": venue})
                
        except Exception as render_error:
            st.warning("Live dashboard rendering failed due to incomplete data.")
            st.write(f"Error details: {render_error}")
            st.markdown("<script>window.parent.document.querySelector('iframe').style.opacity = '1';</script>", unsafe_allow_html=True)
            
    # Move auto refresh here so the UI renders FIRST
    if use_live_data and auto_refresh:
        time.sleep(10)
        st.rerun()


# -----------------------------------------------------------------------------
# PAGE: Team Analysis
# -----------------------------------------------------------------------------
elif page == "📊 Team Analysis":
    render_hero_safe("Team Analytics", "Historical analysis and win distributions.")
    st.subheader("Filter Match Data")
    col1, col2 = st.columns(2)
    with col1:
        selected_season = st.selectbox("Select Season", ["All"] + list(sorted(matches['season'].dropna().unique(), reverse=True)))
    with col2:
        selected_team = st.selectbox("Select Team", ["All"] + list(matches['team1'].dropna().unique()))
        
    filtered_matches = matches.copy()
    if selected_season != "All":
        filtered_matches = filtered_matches[filtered_matches['season'] == selected_season]
    if selected_team != "All":
        filtered_matches = filtered_matches[(filtered_matches['team1'] == selected_team) | (filtered_matches['team2'] == selected_team)]
        
    st.markdown(f"**Showing data for {filtered_matches.shape[0]} matches.**")
    
    win_counts = filtered_matches['winner'].value_counts().reset_index()
    win_counts.columns = ['Team', 'Wins']
    win_counts = win_counts[win_counts['Team'] != 'No Result']
    
    fig = px.bar(win_counts, x='Team', y='Wins', color='Wins', color_continuous_scale='Viridis', title="Total Wins")
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig, use_container_width=True)

# -----------------------------------------------------------------------------
# PAGE: Player Analytics
# -----------------------------------------------------------------------------
elif page == "🧠 Player Analytics":
    render_hero_safe("Player Intelligence", "Scientifically derived MVP rankings.")
    components.render_impact_formula_explanation()
    
    st.markdown("---")
    st.subheader("Player Impact Scores")
    batting_impact, bowling_impact = fe.get_player_impact_scores(deliveries)
    
    col1, col2 = st.columns(2)
    with col1:
        st.write("### 🏏 Top Batsmen")
        top_batsmen = batting_impact.sort_values(by='bat_impact', ascending=False).head(10)
        fig_bat = px.bar(top_batsmen, x='bat_impact', y='batter', color='bat_impact', color_continuous_scale='Blues', orientation='h')
        fig_bat.update_layout(yaxis={'categoryorder':'total ascending'}, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_bat, use_container_width=True)
        
    with col2:
        st.write("### 🎯 Top Bowlers")
        top_bowlers = bowling_impact.sort_values(by='bowl_impact', ascending=False).head(10)
        fig_bowl = px.bar(top_bowlers, x='bowl_impact', y='bowler', color='bowl_impact', color_continuous_scale='Purples', orientation='h')
        fig_bowl.update_layout(yaxis={'categoryorder':'total ascending'}, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_bowl, use_container_width=True)

# -----------------------------------------------------------------------------
# PAGE: Prediction Models
# -----------------------------------------------------------------------------
elif page == "🔮 Model Evaluation":
    render_hero_safe("Model Evaluation", "Comparative analysis of ML models.")
    
    if eval_results is None:
        st.info("Models were already trained. To view metrics, restart the server to trigger a re-train, or implement a manual retrain button.")
        if st.button("Run Model Training & Evaluation"):
            with st.spinner("Training models..."):
                df_prematch = fe.create_prematch_dataset(matches)
                df_encoded, encoders = fe.encode_features(df_prematch)
                eval_results, best_model_name, m = ml_model.train_and_evaluate_models(df_encoded)
                st.success(f"Training complete! Best Model: {best_model_name}")
                st.rerun()
                
    if eval_results is not None:
        st.markdown("### Academic Evaluation Metrics")
        
        metrics_data = []
        for model_name, metrics in eval_results.items():
            metrics_data.append({
                'Model': model_name,
                'Accuracy': f"{metrics['Accuracy']:.4f}",
                'Precision': f"{metrics['Precision']:.4f}",
                'Recall': f"{metrics['Recall']:.4f}",
                'F1 Score': f"{metrics['F1 Score']:.4f}"
            })
        st.table(pd.DataFrame(metrics_data))
        
        st.markdown("---")
        st.markdown("### Performance Visualizations")
        fig_metrics, fig_roc = ml_model.generate_evaluation_plots(eval_results)
        
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(fig_metrics, use_container_width=True)
        with c2:
            st.plotly_chart(fig_roc, use_container_width=True)
            
        st.markdown("---")
        st.markdown("### Selected Model Strategy")
        st.write("The model predicting the pre-match winner with the highest accuracy is saved automatically as `model.pkl` in the root directory for live inference.")

# -----------------------------------------------------------------------------
# PAGE: Research Methodology
# -----------------------------------------------------------------------------
elif page == "📄 Research Methodology":
    render_hero_safe("Research Documentation", "Academic framework for the IPL Analytics Platform.")
    
    st.markdown("## 1. Problem Statement")
    st.write("Cricket is a highly dynamic game where pre-match and in-game parameters heavily influence the outcome. This research aims to predict the winner of IPL matches based on historical data and to accurately measure player impact using a novel formula, providing a robust pipeline for real-time analytics.")
    
    st.markdown("## 2. Dataset Description")
    st.write("The project utilizes a historical dataset of IPL matches and ball-by-ball deliveries (2008–2024). This extensive dataset provides team matchups, venues, toss outcomes, and detailed delivery information, which forms the basis for feature extraction.")
    
    st.markdown("## 3. Feature Engineering")
    st.write("**Pre-Match Prediction Model**: Features extracted include `team1`, `team2`, `toss_winner`, and `venue`. Missing values were handled securely to prevent data leakage.")
    st.write("**Player Impact Score**: A scientifically formulated metric to rank bowlers beyond traditional economy rates.")
    components.render_impact_formula_explanation()
    
    st.markdown("## 4. Model Selection")
    st.write("We evaluated `Logistic Regression` for its interpretability and `Random Forest` for its ability to capture non-linear relationships and interactions among categorical features like teams and venues.")
    
    st.markdown("## 5. Evaluation Metrics")
    st.write("Models were evaluated using `Accuracy`, `Precision`, `Recall`, and `F1-Score` to account for any slight imbalances in team win frequencies.")
    
    st.markdown("## 6. Results & Insights")
    st.write("The evaluation dashboard dynamically visualizes the performance of these models. Random Forest consistently provides a more nuanced understanding of venue-specific team performances. The live dashboard actively feeds the selected best model real-time API data to render real-world insights.")
