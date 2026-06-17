import streamlit as st
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

st.set_page_config(
    page_title="AgriVerse AI - Smart Farming",
    page_icon="🌾",
    layout="wide",
)

crop_page = st.Page(str(BASE / "pages/01_Crop_Recommendation.py"), title="Crop Recommendation", icon="🌾")
yield_page = st.Page(str(BASE / "pages/02_Yield_Prediction.py"), title="Yield Prediction", icon="📊")
soil_page = st.Page(str(BASE / "pages/03_Soil_Analysis.py"), title="Soil Analysis", icon="🧪")
weather_page = st.Page(str(BASE / "pages/04_Weather_Advisory.py"), title="Weather Advisory", icon="🌤️")
data_page = st.Page(str(BASE / "pages/05_Dataset_Overview.py"), title="Data Pipeline", icon="📂")

pg = st.navigation(
    {
        "🌱 AI Modules": [crop_page, yield_page, soil_page, weather_page],
        "📁 Data": [data_page],
    },
    position="sidebar",
)

pg.run()
