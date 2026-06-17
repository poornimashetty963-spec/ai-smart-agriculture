import streamlit as st

BOTTOM_NAV_CSS = """
<style>
    /* Hide default sidebar */
    section[data-testid="stSidebar"] {
        display: none !important;
    }

    /* Main content full width */
    div[data-testid="stAppViewBlockContainer"] {
        padding-bottom: 90px !important;
        max-width: 1200px;
        margin: 0 auto;
    }

    div[data-testid="stAppViewContainer"] > section:first-child {
        padding-left: 0 !important;
    }

    .stApp {
        background: linear-gradient(135deg, #0F172A 0%, #1B5E20 30%, #0F172A 70%);
    }

    .main > div {
        padding-bottom: 90px;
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

    .emerald-text { color: #00C853 !important; }
    .sky-text { color: #4FC3F7 !important; }
    .gold-text { color: #FFD54F !important; }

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

    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-15px); }
    }
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    @keyframes slideInUp {
        from { transform: translateY(40px); opacity: 0; }
        to { transform: translateY(0); opacity: 1; }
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

    .animate-float { animation: float 3s ease-in-out infinite; }
    .animate-fade-in { animation: fadeIn 1s ease-out; }
    .animate-slide-up { animation: slideInUp 0.8s ease-out; }

    .cloud {
        position: fixed;
        font-size: 60px;
        opacity: 0.3;
        animation: cloudMove 25s linear infinite;
        pointer-events: none;
        z-index: 0;
    }

    .hero-title {
        font-size: 3.5rem !important;
        font-weight: 800 !important;
        line-height: 1.2 !important;
        margin-bottom: 0.5rem !important;
    }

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

    /* Bottom Navigation Bar */
    .bnav-container {
        position: fixed;
        bottom: 16px;
        left: 50%;
        transform: translateX(-50%);
        background: rgba(15, 23, 42, 0.85);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 20px;
        padding: 6px 8px;
        display: flex;
        gap: 2px;
        z-index: 9999;
        box-shadow: 0 8px 32px rgba(0,0,0,0.4);
        max-width: 95vw;
        overflow-x: auto;
    }

    a.bnav-item {
        text-decoration: none;
        color: inherit;
    }

    .bnav-item {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 6px 10px;
        border-radius: 14px;
        cursor: pointer;
        transition: all 0.25s ease;
        min-width: 52px;
        background: transparent;
        border: 1px solid transparent;
        user-select: none;
    }
    .bnav-item:hover {
        background: rgba(0,200,83,0.1);
        border-color: rgba(0,200,83,0.2);
        transform: translateY(-2px);
    }
    .bnav-item.active {
        background: rgba(0,200,83,0.15);
        border-color: rgba(0,200,83,0.3);
        box-shadow: 0 0 20px rgba(0,200,83,0.15);
    }
    .bnav-item.active .bnav-icon {
        transform: scale(1.1);
    }
    .bnav-item.active .bnav-label {
        color: #00C853;
    }

    .bnav-icon {
        font-size: 1.2rem;
        transition: transform 0.2s;
        line-height: 1;
    }
    .bnav-label {
        font-size: 0.6rem;
        color: #94A3B8;
        margin-top: 2px;
        font-weight: 500;
        transition: color 0.2s;
        white-space: nowrap;
    }
    .bnav-item:hover .bnav-label {
        color: #E2E8F0;
    }

    @media (max-width: 768px) {
        .bnav-container {
            padding: 4px 4px;
            border-radius: 16px;
            bottom: 10px;
        }
        .bnav-item {
            padding: 4px 6px;
            min-width: 40px;
        }
        .bnav-icon {
            font-size: 1rem;
        }
        .bnav-label {
            font-size: 0.55rem;
        }
        .hero-title { font-size: 2rem !important; }
    }

    @media (max-width: 480px) {
        .bnav-item {
            padding: 3px 4px;
            min-width: 34px;
        }
        .bnav-icon { font-size: 0.85rem; }
        .bnav-label { font-size: 0.5rem; }
    }
</style>
"""

def apply_css():
    st.markdown(BOTTOM_NAV_CSS, unsafe_allow_html=True)
