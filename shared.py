import os
import pandas as pd
import streamlit as st

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    * { font-family: 'Inter', sans-serif; }

    .stApp {
        background: linear-gradient(135deg, #0F172A 0%, #1B5E20 30%, #0F172A 70%);
    }

    h1, h2, h3, h4, h5, h6 {
        font-weight: 700 !important;
        letter-spacing: -0.02em !important;
    }

    .glass-card {
        background: rgba(255,255,255,0.05);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 24px;
        transition: all 0.3s ease;
    }
    .glass-card:hover {
        border-color: rgba(0,200,83,0.3);
        box-shadow: 0 8px 32px rgba(0,200,83,0.1);
        transform: translateY(-2px);
    }

    .gradient-text {
        background: linear-gradient(135deg, #00C853, #4FC3F7, #FFD54F);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .emerald-text {
        color: #00C853 !important;
    }
    .sky-text {
        color: #4FC3F7 !important;
    }
    .gold-text {
        color: #FFD54F !important;
    }

    .stButton > button {
        background: linear-gradient(135deg, #00C853, #1B5E20) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 32px !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(0,200,83,0.3) !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0,200,83,0.4) !important;
    }

    div[data-testid="stMetricValue"] {
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        color: #00C853 !important;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.9rem !important;
        color: #94A3B8 !important;
    }

    .stSelectbox > div > div, .stNumberInput > div > div, .stSlider > div {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 10px !important;
    }

    .stSelectbox > div > div:focus-within, .stNumberInput > div > div:focus-within {
        border-color: #00C853 !important;
        box-shadow: 0 0 0 2px rgba(0,200,83,0.2) !important;
    }

    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0A0F1E 0%, #1B5E20 100%) !important;
        border-right: 1px solid rgba(255,255,255,0.05) !important;
    }
    div[data-testid="stSidebar"] .stSelectbox, 
    div[data-testid="stSidebar"] .stNumberInput {
        background: transparent !important;
    }

    section[data-testid="stSidebar"] > div {
        padding-top: 2rem;
    }

    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }
    .status-low { background: rgba(0,200,83,0.15); color: #00C853; }
    .status-moderate { background: rgba(255,213,79,0.15); color: #FFD54F; }
    .status-high { background: rgba(255,82,82,0.15); color: #FF5252; }

    .result-box {
        background: linear-gradient(135deg, rgba(0,200,83,0.1), rgba(79,195,247,0.1));
        border: 1px solid rgba(0,200,83,0.2);
        border-radius: 16px;
        padding: 24px;
        margin: 16px 0;
    }

    .stDataFrame {
        background: rgba(255,255,255,0.03) !important;
        border-radius: 12px !important;
    }
    .stDataFrame thead tr th {
        background: rgba(0,200,83,0.1) !important;
        color: #00C853 !important;
    }

    h1 { font-size: 2.5rem !important; }
    h2 { font-size: 1.8rem !important; margin-top: 1.5rem !important; }

    ::-webkit-scrollbar { width: 8px; }
    ::-webkit-scrollbar-track { background: #0F172A; }
    ::-webkit-scrollbar-thumb { 
        background: linear-gradient(180deg, #00C853, #1B5E20);
        border-radius: 4px;
    }

    hr { border-color: rgba(255,255,255,0.05) !important; }

    div[data-testid="stExpander"] {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
    }

    .badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 600;
        margin-left: 8px;
    }
    .badge-green { background: rgba(0,200,83,0.2); color: #00C853; }
    .badge-blue { background: rgba(79,195,247,0.2); color: #4FC3F7; }
    .badge-gold { background: rgba(255,213,79,0.2); color: #FFD54F; }

    .feature-card {
        text-align: center;
        padding: 20px;
    }
    .feature-card .icon {
        font-size: 2.5rem;
        margin-bottom: 12px;
    }
    .feature-card h3 {
        font-size: 1.1rem;
        margin-bottom: 8px;
    }
    .feature-card p {
        font-size: 0.85rem;
        color: #94A3B8;
    }

    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-15px); }
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    @keyframes slideInLeft {
        from { transform: translateX(-60px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideInRight {
        from { transform: translateX(60px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideInUp {
        from { transform: translateY(40px); opacity: 0; }
        to { transform: translateY(0); opacity: 1; }
    }
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    @keyframes cloudMove {
        0% { transform: translateX(-200px); }
        100% { transform: translateX(calc(100vw + 200px)); }
    }
    @keyframes droneFly {
        0% { transform: translate(0, 0) rotate(0deg); }
        25% { transform: translate(60px, -40px) rotate(3deg); }
        50% { transform: translate(120px, -20px) rotate(-2deg); }
        75% { transform: translate(180px, -50px) rotate(4deg); }
        100% { transform: translate(240px, 0) rotate(0deg); }
    }
    @keyframes typing {
        from { width: 0; }
        to { width: 100%; }
    }
    @keyframes blink {
        50% { border-color: transparent; }
    }
    @keyframes shimmer {
        0% { background-position: -200% center; }
        100% { background-position: 200% center; }
    }

    .animate-float { animation: float 3s ease-in-out infinite; }
    .animate-pulse { animation: pulse 2s ease-in-out infinite; }
    .animate-slide-left { animation: slideInLeft 0.8s ease-out; }
    .animate-slide-right { animation: slideInRight 0.8s ease-out; }
    .animate-slide-up { animation: slideInUp 0.8s ease-out; }
    .animate-fade-in { animation: fadeIn 1s ease-out; }

    .typewriter-wrapper {
        display: inline-block;
        position: relative;
    }
    .typewriter-text {
        overflow: hidden;
        white-space: nowrap;
        border-right: 3px solid #00C853;
        animation: typing 3s steps(40) 1s forwards, blink 0.75s step-end infinite;
        width: 0;
        display: inline-block;
        font-size: 1.2rem;
    }
    .typewriter-text.done {
        border-right: 3px solid transparent;
        width: 100%;
    }

    .cloud {
        position: fixed;
        font-size: 60px;
        opacity: 0.3;
        animation: cloudMove 25s linear infinite;
        pointer-events: none;
        z-index: 0;
    }
    .cloud:nth-child(1) { top: 8%; animation-duration: 30s; font-size: 50px; }
    .cloud:nth-child(2) { top: 18%; animation-duration: 22s; animation-delay: -8s; font-size: 40px; }
    .cloud:nth-child(3) { top: 12%; animation-duration: 35s; animation-delay: -15s; font-size: 65px; opacity: 0.2; }

    .drone-wrapper {
        position: fixed;
        top: 15%;
        right: 10%;
        font-size: 48px;
        animation: droneFly 6s ease-in-out infinite;
        pointer-events: none;
        z-index: 1;
        filter: drop-shadow(0 0 15px rgba(0,200,83,0.4));
    }

    .scroll-indicator {
        position: absolute;
        bottom: 30px;
        left: 50%;
        transform: translateX(-50%);
        animation: float 2s ease-in-out infinite;
        cursor: pointer;
    }

    .hero-title {
        font-size: 3.5rem !important;
        font-weight: 800 !important;
        line-height: 1.2 !important;
        margin-bottom: 0.5rem !important;
    }
    .hero-subtitle {
        font-size: 1.3rem !important;
        color: #94A3B8 !important;
        margin-bottom: 2rem !important;
    }

    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
        gap: 16px;
        margin: 24px 0;
    }

    .dashboard-section {
        margin-top: 60px;
        padding: 40px 0;
    }

    @media (max-width: 768px) {
        .hero-title { font-size: 2rem !important; }
        .hero-subtitle { font-size: 1rem !important; }
        .stats-grid { grid-template-columns: repeat(2, 1fr); }
    }
</style>
"""


def apply_custom_css():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def load_csv(filename):
    path = os.path.join(DATA_DIR, filename)
    if os.path.exists(path):
        return pd.read_csv(path)
    return None


def page_header(title, subtitle, emoji):
    st.markdown(f"""
    <div class="glass-card animate-slide-up" style="margin-bottom: 28px;">
        <div style="display: flex; align-items: center; gap: 16px;">
            <span style="font-size: 2.5rem;">{emoji}</span>
            <div>
                <h1 style="margin: 0;">{title}</h1>
                <p style="margin: 4px 0 0 0; color: #94A3B8;">{subtitle}</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def result_card(title, content_dict):
    items = "".join(
        f'<div style="display: flex; justify-content: space-between; padding: 8px 0; '
        f'border-bottom: 1px solid rgba(255,255,255,0.05);">'
        f'<span style="color: #94A3B8;">{k}</span>'
        f'<span style="color: #E2E8F0; font-weight: 600;">{v}</span></div>'
        for k, v in content_dict.items()
    )
    st.markdown(f"""
    <div class="glass-card" style="margin: 16px 0;">
        <h3 style="margin: 0 0 12px 0; color: #00C853;">{title}</h3>
        {items}
    </div>
    """, unsafe_allow_html=True)


def recommendation_card(crop, confidence, rank):
    color = "#00C853" if rank == 1 else "#4FC3F7" if rank == 2 else "#FFD54F"
    badge = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉"
    st.markdown(f"""
    <div class="glass-card" style="text-align: center; border-left: 4px solid {color};">
        <div style="font-size: 2rem;">{badge}</div>
        <h2 style="margin: 8px 0; color: {color};">{crop}</h2>
        <div style="font-size: 1.5rem; font-weight: 700; color: {color};">{confidence}%</div>
        <div style="color: #94A3B8; font-size: 0.85rem;">Confidence Score</div>
    </div>
    """, unsafe_allow_html=True)


def info_card(title, value, unit="", icon=""):
    st.markdown(f"""
    <div class="glass-card" style="text-align: center;">
        <div style="font-size: 2rem;">{icon}</div>
        <div style="font-size: 1.8rem; font-weight: 800; color: #00C853;">{value}</div>
        <div style="color: #94A3B8;">{title}</div>
        {f'<div style="color: #64748B; font-size: 0.8rem;">{unit}</div>' if unit else ''}
    </div>
    """, unsafe_allow_html=True)


def sidebar_footer():
    with st.sidebar:
        st.markdown("<br><br><hr>", unsafe_allow_html=True)
        st.markdown("""
        <div style="text-align: center; padding: 12px;">
            <p style="color: #4FC3F7; font-size: 0.8rem; margin: 0;">
                🌾 AgriVerse AI v1.0
            </p>
            <p style="color: #64748B; font-size: 0.7rem; margin: 4px 0;">
                Smart Agriculture Advisory
            </p>
        </div>
        """, unsafe_allow_html=True)
