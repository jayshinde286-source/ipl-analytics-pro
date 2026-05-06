import streamlit as st

def inject_custom_css():
    """Injects custom CSS to create a vibrant, glassmorphism, and premium UI."""
    bg_css = """
    /* Premium Animated Dark Gradient Background */
    .stApp {
        background: linear-gradient(-45deg, #0f2027, #203a43, #2c5364, #1b262c);
        background-size: 400% 400%;
        animation: gradientBG 15s ease infinite;
        color: #f8f9fa;
        font-family: 'Inter', sans-serif;
    }
    @keyframes gradientBG {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Header and Navigation */
    header {visibility: hidden;}
    [data-testid="stSidebar"] {
        background: rgba(15, 20, 25, 0.6);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border-right: 1px solid rgba(255,255,255,0.05);
    }
    
    /* Input Fields */
    div[data-baseweb="input"], div[data-baseweb="base-input"], div[data-baseweb="select"] {
        background-color: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 8px !important;
        transition: all 0.3s ease !important;
    }
    div[data-baseweb="input"]:focus-within, div[data-baseweb="base-input"]:focus-within {
        border-color: #00f2fe !important;
        box-shadow: 0 0 15px rgba(0, 242, 254, 0.4) !important;
        background-color: rgba(0, 0, 0, 0.6) !important;
    }
    input, .st-emotion-cache-1wivap2, span[data-baseweb="select-value"] {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    label {
        color: #e0e0e0 !important;
        font-weight: 600 !important;
    }
    
    /* Sidebar Navigation Visibility */
    [data-testid="stSidebarNav"] span, [data-testid="stSidebar"] span, [data-testid="stSidebar"] p {
        color: #e6edf3 !important;
        font-size: 1.05rem !important;
        font-weight: 500 !important;
    }
    
    /* Glowing Animated Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #00c6ff 0%, #0072ff 100%);
        color: white !important;
        border: none;
        border-radius: 8px;
        font-weight: 700;
        padding: 0.6rem 1.5rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 114, 255, 0.4);
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stButton>button:hover {
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 8px 25px rgba(0, 114, 255, 0.6);
        background: linear-gradient(135deg, #0072ff 0%, #00c6ff 100%);
    }
    
    /* Glassmorphism Cards */
    .glass-card {
        background: rgba(22, 27, 34, 0.4);
        backdrop-filter: blur(15px);
        -webkit-backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
        overflow: hidden;
    }
    .glass-card:hover {
        border-color: rgba(88, 166, 255, 0.5);
        transform: translateY(-10px);
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.5), 0 0 20px rgba(88, 166, 255, 0.2);
    }
    
    .metric-title {
        font-size: 1rem;
        color: #a371f7;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 0.8rem;
    }
    .metric-value {
        font-size: 2.5rem;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #ffffff, #c9d1d9);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* Vibrant Hero Section */
    .hero {
        position: relative;
        background: linear-gradient(135deg, rgba(88,166,255,0.1) 0%, rgba(163,113,247,0.1) 100%);
        padding: 4rem 2rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
        overflow: hidden;
        box-shadow: 0 10px 30px rgba(0,0,0,0.4);
    }
    .hero::after {
        content: '';
        position: absolute;
        top: -50%; left: -50%;
        width: 200%; height: 200%;
        background: radial-gradient(circle, rgba(163,113,247,0.05) 0%, transparent 50%);
        animation: spin 20s linear infinite;
        z-index: 0;
    }
    @keyframes spin { 100% { transform: rotate(360deg); } }
    
    .hero h1 {
        position: relative;
        z-index: 1;
        font-size: 4rem;
        background: linear-gradient(to right, #00f2fe, #4facfe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
        font-weight: 800;
        letter-spacing: -1px;
    }
    .hero p {
        position: relative;
        z-index: 1;
        font-size: 1.4rem;
        color: #e6edf3;
        font-weight: 300;
    }
    
    /* Banners */
    .banner-live {
        background: rgba(255, 75, 75, 0.15);
        border-left: 4px solid #ff4b4b;
        color: #ffb4b4;
        padding: 10px 15px;
        border-radius: 4px;
        font-weight: 600;
        margin-bottom: 20px;
    }
    .banner-historical {
        background: rgba(252, 163, 17, 0.15);
        border-left: 4px solid #fca311;
        color: #fce4b4;
        padding: 10px 15px;
        border-radius: 4px;
        font-weight: 600;
        margin-bottom: 20px;
    }
    """

    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&display=swap');
    {bg_css}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

def render_hero(title, subtitle):
    st.markdown(f"""
    <div class="hero">
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)

def render_metric_card(title, value):
    st.markdown(f"""
    <div class="glass-card">
        <div class="metric-title">{title}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

def render_banner(is_live):
    if is_live:
        st.markdown('<div class="banner-live">🔴 Live match data from CricAPI</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="banner-historical">⚠️ Showing historical IPL data (2008–2024), not live match</div>', unsafe_allow_html=True)

def render_impact_formula_explanation():
    with st.expander("ℹ️ How is Bowler Impact Calculated?"):
        st.markdown("""
        **Scientifically Defined Bowler Impact Formula:**
        
        `impact = (wickets * 25) + (dot_balls * 1.5) + (maidens * 10) - (economy * 5)`
        
        * **Wickets (25 pts)**: Extracted where `dismissal_kind` is NOT NULL. High weight due to match-changing potential.
        * **Dot Balls (1.5 pts)**: Counted where `total_runs == 0` for a specific delivery. Rewards building pressure.
        * **Maidens (10 pts)**: Calculated per `match_id` + `over` where the sum of `total_runs == 0` for the entire over.
        * **Economy (-5 pts)**: Calculated as `(runs / balls) * 6`. Penalizes expensive bowling spells.
        """)
