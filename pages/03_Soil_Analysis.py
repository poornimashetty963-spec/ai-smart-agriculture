import streamlit as st
import os, sys, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from src.module7_soil_analysis import analyze_soil_sample, NUTRIENT_RANGES, PH_RANGES, SOIL_TEXTURE_GUIDE
from shared import apply_custom_css, page_header, sidebar_footer

st.set_page_config(page_title="Soil Analysis - AgriVerse AI", page_icon="🧪", layout="wide")
apply_custom_css()

page_header("🧪 Module 7: Soil Analysis Engine", "Analyze soil quality, nutrient levels, and get actionable farming advice", "🧪")

with st.sidebar:
    st.markdown("<h3 style='color: #00C853;'>🧪 Soil Test Values</h3>", unsafe_allow_html=True)
    st.markdown("Enter your soil test results below:", unsafe_allow_html=True)
    n = st.number_input("Nitrogen (mg/kg)", 0, 200, 60, help="Optimal: 40-80")
    p = st.number_input("Phosphorus (mg/kg)", 0, 200, 45, help="Optimal: 30-60")
    k = st.number_input("Potassium (mg/kg)", 0, 200, 40, help="Optimal: 25-55")
    ph_val = st.slider("Soil pH", 0.0, 14.0, 6.5, 0.1, help="Optimal: 6.5-7.3")
    oc = st.number_input("Organic Carbon (%)", 0.0, 5.0, 1.0, 0.1, help="Optimal: 0.5-1.5%")
    sand = st.number_input("Sand (%)", 0, 100, 40)
    silt = st.number_input("Silt (%)", 0, 100, 30)
    clay = st.number_input("Clay (%)", 0, 100, 30)
    analyze_btn = st.button("🔬 Analyze Soil", use_container_width=True)

sidebar_footer()

if analyze_btn:
    with st.spinner("🔬 Analyzing soil sample..."):
        if clay >= 35:
            soil_type = "Clay"
        elif silt >= 30 and clay >= 25:
            soil_type = "Clay Loam"
        elif sand >= 55:
            soil_type = "Sandy"
        elif sand >= 45 and clay <= 25:
            soil_type = "Sandy Loam"
        else:
            soil_type = "Loamy"

        row = pd.Series({
            "Nitrogen": n, "Phosphorus": p, "Potassium": k,
            "pH": ph_val, "OrganicCarbon": oc,
            "Sand": sand, "Silt": silt, "SoilType": soil_type,
            "QualityScore": compute_quality_score(n, p, k, ph_val, oc),
            "FertilityScore": compute_fertility_score(n, p, k, oc),
        })
        analysis = analyze_soil_sample(row)

        analysis["soil_quality"] = analysis.get("quality_label")
        analysis["soil_health_score"] = analysis.get("health_percentage")
        qs = analysis.get("quality_score", 50)
        analysis["soil_risk"] = "High" if qs < 40 else "Moderate" if qs < 60 else "Low"
        st.session_state["soil_result"] = analysis

    st.markdown("---")
    st.subheader("📋 Soil Analysis Report")

    col1, col2 = st.columns([1, 1])

    with col1:
        oh = analysis.get("overall_health", "Unknown")
        hp = analysis.get("health_percentage", 0)
        oh_icon = "✅" if oh == "Healthy" else "⚠️"
        oh_color = "#00C853" if oh == "Healthy" else "#FFD54F"

        st.markdown(f"""
        <div class="glass-card">
            <h3 style="color: #00C853; margin: 0 0 12px 0;">🌍 Overall Assessment</h3>
            <div style="display: flex; justify-content: space-between; padding: 8px 0;">
                <span style="color: #94A3B8;">Soil Type</span>
                <span style="font-weight: 600;">{analysis.get('soil_type', 'N/A')}</span>
            </div>
            <div style="display: flex; justify-content: space-between; padding: 8px 0;">
                <span style="color: #94A3B8;">Texture</span>
                <span style="font-weight: 600;">{analysis.get('texture_guide', 'N/A')[:40]}</span>
            </div>
            <div style="display: flex; justify-content: space-between; padding: 8px 0;">
                <span style="color: #94A3B8;">Health Status</span>
                <span style="font-weight: 600; color: {oh_color};">{oh_icon} {oh} ({hp}%)</span>
            </div>
            <div style="display: flex; justify-content: space-between; padding: 8px 0;">
                <span style="color: #94A3B8;">Quality</span>
                <span style="font-weight: 600;">{analysis.get('quality_label', 'N/A')} ({analysis.get('quality_score', 'N/A')}/100)</span>
            </div>
            <div style="display: flex; justify-content: space-between; padding: 8px 0;">
                <span style="color: #94A3B8;">Fertility</span>
                <span style="font-weight: 600;">{analysis.get('fertility_label', 'N/A')}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        ph_info = analysis.get("pH", {})
        ph_cat = ph_info.get("category", "N/A")
        ph_val_disp = ph_info.get("value", "N/A")
        st.markdown(f"""
        <div class="glass-card">
            <h3 style="color: #4FC3F7; margin: 0 0 12px 0;">⚗️ pH Analysis</h3>
            <div style="text-align: center; padding: 12px;">
                <div style="font-size: 3rem; font-weight: 800; color: #4FC3F7;">{ph_val_disp}</div>
                <div style="color: #4FC3F7; font-weight: 600;">{ph_cat}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("🧬 Nutrient Analysis")

    nutrient_cols = st.columns(4)
    for i, nutrient in enumerate(["Nitrogen", "Phosphorus", "Potassium", "OrganicCarbon"]):
        with nutrient_cols[i]:
            if nutrient in analysis:
                info = analysis[nutrient]
                status = info["status"]
                val = info["value"]
                if status == "Optimal":
                    scolor, sicon = "#00C853", "✅"
                elif status == "Deficient":
                    scolor, sicon = "#FFD54F", "⚠️"
                else:
                    scolor, sicon = "#FF5252", "📈"
                st.markdown(f"""
                <div class="glass-card" style="text-align: center;">
                    <div style="font-size: 1.5rem;">{sicon}</div>
                    <div style="font-weight: 700; color: #E2E8F0;">{nutrient[:4]}</div>
                    <div style="font-size: 1.5rem; font-weight: 700; color: {scolor};">{val}</div>
                    <div style="color: {scolor}; font-size: 0.85rem;">{status}</div>
                    <div style="color: #94A3B8; font-size: 0.75rem;">{info.get('health', '')}</div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("💡 Recommendations")

    recs = analysis.get("recommendations", [])
    if recs:
        for rec in recs:
            icon = "✅" if "✅" in rec else "🔼" if "🔼" in rec else "🔽" if "🔽" in rec else "💧" if "💧" in rec else "🌱" if "🌱" in rec else "⚠️" if "⚠️" in rec else "🚨"
            clean = rec.replace("✅ ", "").replace("🔼 ", "").replace("🔽 ", "").replace("💧 ", "").replace("🌱 ", "").replace("⚠️ ", "").replace("🚨 ", "")
            st.markdown(f"""
            <div class="glass-card" style="padding: 12px 20px; margin: 8px 0;">
                <span style="font-size: 1.2rem; margin-right: 12px;">{icon}</span>
                <span style="color: #E2E8F0;">{clean}</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No specific recommendations. Soil is in good condition.")

else:
    st.info("👈 Enter soil test values in the sidebar and click **Analyze Soil** to get a detailed report.")

    with st.expander("📖 Understanding Soil Parameters"):
        st.markdown("""
        <div class="glass-card">
            <h4>Optimal Nutrient Ranges</h4>
            <table style="width: 100%;">
                <tr><th>Nutrient</th><th>Deficient</th><th>Optimal</th><th>Excessive</th></tr>
                <tr><td>Nitrogen</td><td>0 - 40</td><td>40 - 80</td><td>80 - 200</td></tr>
                <tr><td>Phosphorus</td><td>0 - 30</td><td>30 - 60</td><td>60 - 150</td></tr>
                <tr><td>Potassium</td><td>0 - 25</td><td>25 - 55</td><td>55 - 150</td></tr>
                <tr><td>Organic Carbon</td><td>0 - 0.5%</td><td>0.5 - 1.5%</td><td>1.5 - 5%</td></tr>
            </table>
            <h4 style="margin-top: 16px;">pH Categories</h4>
            <p>Acidic: 0-6.0 | Slightly Acidic: 6.0-6.5 | Neutral: 6.5-7.3 | Slightly Alkaline: 7.3-8.0 | Alkaline: 8.0-14</p>
        </div>
        """, unsafe_allow_html=True)


def compute_quality_score(n, p, k, ph, oc):
    score = 0
    if 6.0 <= ph <= 7.5: score += 20
    elif 5.5 <= ph < 6.0 or 7.5 < ph <= 8.0: score += 10
    if oc >= 1.0: score += 20
    elif oc >= 0.5: score += 10
    if 40 <= n <= 90: score += 20
    if 30 <= p <= 70: score += 20
    if 25 <= k <= 60: score += 20
    return min(score, 100)


def compute_fertility_score(n, p, k, oc):
    score = 0
    if 60 <= n <= 90: score += 25
    elif 40 <= n < 60: score += 15
    if 40 <= p <= 70: score += 25
    elif 25 <= p < 40: score += 15
    if 35 <= k <= 60: score += 25
    elif 20 <= k < 35: score += 15
    if 0.8 <= oc <= 1.8: score += 25
    elif 0.4 <= oc < 0.8: score += 15
    return min(score, 100)
