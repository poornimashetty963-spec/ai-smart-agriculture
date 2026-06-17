import streamlit as st
import os, sys, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from src.module8_weather_advisory import (
    analyze_weather_record, TEMP_RANGES, HUMIDITY_RANGES,
    RAINFALL_RANGES, WIND_RANGES, SEASON_CROPS, SEASON_ACTIVITIES
)
from shared import apply_custom_css, page_header, sidebar_footer

st.set_page_config(page_title="Weather Advisory - AgriVerse AI", page_icon="🌤️", layout="wide")
apply_custom_css()

page_header("🌤️ Module 8: Weather Advisory System", "Weather risk assessment, disease prediction, and smart farming recommendations", "🌤️")

SEASONS = ["Rabi", "Summer", "Monsoon", "Autumn"]
CONDITIONS = ["Clear", "Cloudy", "Rainy", "Stormy", "Hot"]

with st.sidebar:
    st.markdown("<h3 style='color: #4FC3F7;'>🌤️ Weather Conditions</h3>", unsafe_allow_html=True)
    season = st.selectbox("Season", SEASONS)
    condition = st.selectbox("Weather Condition", CONDITIONS)
    temp = st.number_input("Temperature (°C)", 0.0, 50.0, 25.0)
    humidity = st.number_input("Humidity (%)", 0, 100, 65)
    rainfall = st.number_input("Rainfall (mm)", 0, 400, 50)
    wind_speed = st.number_input("Wind Speed (km/h)", 0.0, 50.0, 10.0)
    advise_btn = st.button("🌤️ Get Advisory", use_container_width=True)

sidebar_footer()

if advise_btn:
    with st.spinner("🌤️ Analyzing weather conditions..."):
        row = pd.Series({
            "Temperature": temp, "Humidity": humidity,
            "Rainfall": rainfall, "WindSpeed": wind_speed,
            "Season": season, "WeatherCondition": condition,
        })
        analysis = analyze_weather_record(row)

        analysis["weather_risk"] = analysis.get("risk_level")
        st.session_state["weather_result"] = analysis

    st.markdown("---")
    st.subheader("🌡️ Weather Classification")

    wcols = st.columns(4)
    classifications = [
        ("🌡️ Temp", f"{temp}°C", analysis["Temperature"]["category"]),
        ("💧 Humidity", f"{humidity}%", analysis["Humidity"]["category"]),
        ("🌧️ Rainfall", f"{rainfall}mm", analysis["Rainfall"]["category"]),
        ("💨 Wind", f"{wind_speed} km/h", analysis["WindSpeed"]["category"]),
    ]
    for i, (icon, val, cat) in enumerate(classifications):
        with wcols[i]:
            st.markdown(f"""
            <div class="glass-card" style="text-align: center;">
                <div style="font-size: 1.5rem;">{icon}</div>
                <div style="font-size: 1.3rem; font-weight: 700;">{val}</div>
                <div style="color: #4FC3F7; font-size: 0.85rem;">{cat}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("⚠️ Risk Assessment")

    risk = analysis["risk_level"]
    if risk == "Low":
        risk_color, risk_icon = "#00C853", "✅"
    elif risk == "Moderate":
        risk_color, risk_icon = "#FFD54F", "⚠️"
    else:
        risk_color, risk_icon = "#FF5252", "🚨"

    col_a, col_b = st.columns([1, 1])

    with col_a:
        st.markdown(f"""
        <div class="glass-card" style="text-align: center; border: 2px solid {risk_color};">
            <div style="font-size: 3rem;">{risk_icon}</div>
            <div style="font-size: 2rem; font-weight: 800; color: {risk_color};">{risk}</div>
            <div style="color: #94A3B8;">Weather Risk Level</div>
            <div style="color: #64748B; font-size: 0.85rem;">Score: {analysis['risk_score']}/10</div>
        </div>
        """, unsafe_allow_html=True)

    with col_b:
        st.markdown(f"""
        <div class="glass-card">
            <h4 style="color: {risk_color}; margin: 0 0 12px 0;">📋 Advisory</h4>
            <p style="color: #E2E8F0;">{analysis['advisory']}</p>
        </div>
        """, unsafe_allow_html=True)

    if analysis.get("risk_factors"):
        st.markdown("#### 🔍 Risk Factors Identified")
        risk_cols = st.columns(len(analysis["risk_factors"]))
        for i, factor in enumerate(analysis["risk_factors"]):
            with risk_cols[i]:
                st.markdown(f"""
                <div class="glass-card" style="text-align: center; padding: 12px;">
                    <div style="color: #FFD54F; font-weight: 600; font-size: 0.9rem;">⚠️ {factor}</div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("🦠 Disease Risk Assessment")

    disease_risks = analysis.get("disease_risks", [])
    if disease_risks:
        dcols = st.columns(len(disease_risks))
        for i, dr in enumerate(disease_risks):
            with dcols[i]:
                d_risk = dr["risk"]
                d_color = "#00C853" if d_risk == "Low" else "#FFD54F" if d_risk == "Moderate" else "#FF5252"
                d_icon = "✅" if d_risk == "Low" else "⚠️" if d_risk == "Moderate" else "🚨"
                st.markdown(f"""
                <div class="glass-card" style="text-align: center;">
                    <div style="font-size: 1.5rem;">{d_icon}</div>
                    <div style="font-weight: 700; color: #E2E8F0; font-size: 0.9rem;">{dr['disease']}</div>
                    <div style="font-size: 1.2rem; font-weight: 700; color: {d_color};">{d_risk}</div>
                    <div style="color: #94A3B8; font-size: 0.8rem;">{dr['score']}% risk</div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 2rem;">✅</div>
            <div style="color: #00C853; font-weight: 600;">Low disease risk under current weather conditions</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("💡 Smart Farming Recommendations")

    recs = analysis.get("recommendations", [])
    if recs:
        for rec in recs:
            st.markdown(f"""
            <div class="glass-card" style="padding: 12px 20px; margin: 8px 0;">
                <span style="color: #E2E8F0;">{rec}</span>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("📅 Seasonal Information")
    suitable = SEASON_CROPS.get(season, [])
    activity = SEASON_ACTIVITIES.get(season, "")
    st.markdown(f"""
    <div class="glass-card">
        <table style="width: 100%;">
            <tr><td style="color: #94A3B8; width: 40%;">Season</td><td style="font-weight: 600;">{season}</td></tr>
            <tr><td style="color: #94A3B8;">Suitable Crops</td><td style="font-weight: 600; color: #00C853;">{', '.join(suitable)}</td></tr>
            <tr><td style="color: #94A3B8;">Farming Activity</td><td style="font-weight: 600; color: #4FC3F7;">{activity}</td></tr>
        </table>
    </div>
    """, unsafe_allow_html=True)

else:
    st.info("👈 Enter current weather conditions in the sidebar and click **Get Advisory** for personalized farming recommendations.")

    with st.expander("📖 Understanding Weather Classifications"):
        st.markdown(f"""
        <div class="glass-card">
            <h4>Temperature Ranges</h4>
            <p>Freezing: 0-10°C | Cold: 10-18°C | Moderate: 18-28°C | Warm: 28-35°C | Hot: 35-50°C</p>
            <h4>Humidity Ranges</h4>
            <p>Very Dry: 0-30% | Dry: 30-50% | Moderate: 50-65% | Humid: 65-80% | Very Humid: 80-100%</p>
            <h4>Rainfall Ranges</h4>
            <p>Dry: 0-10mm | Light: 10-40mm | Moderate: 40-80mm | Heavy: 80-150mm | Extreme: 150mm+</p>
            <h4>Wind Speed Ranges</h4>
            <p>Calm: 0-8 km/h | Moderate: 8-16 km/h | Windy: 16-25 km/h | Stormy: 25+ km/h</p>
        </div>
        """, unsafe_allow_html=True)
