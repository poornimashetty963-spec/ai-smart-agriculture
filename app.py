import streamlit as st
import os
import sys
import json
import pandas as pd
from datetime import datetime
from io import BytesIO

from styles.custom_css import apply_css
from components.charts import (
    create_gauge_chart, create_nutrient_bar_chart, create_crop_suitability_chart,
    create_radar_chart, create_weather_line_chart, create_risk_pie_chart,
    create_disease_bar_chart, display_chart
)
from components.cards import (
    kpi_card, result_card, prediction_card, risk_card,
    nutrient_card, weather_class_card, section_header
)
from utils.crop_predictor import CropPredictor
from utils.yield_predictor import YieldPredictor
from utils.soil_analysis import SoilAnalyzer
from utils.weather_advisory import WeatherAdvisor
from utils.risk_assessment import RiskAssessor
from utils.disease_predictor import DiseasePredictor
from utils.farming_advisor import FarmingAdvisor
from utils.farm_database import FarmDatabase


st.set_page_config(
    page_title="AgriVerse AI - Smart Farming",
    page_icon="🌾",
    layout="wide",
)

apply_css()
NAV_ITEMS = ["home", "crop", "yield", "soil", "weather", "disease", "advisor", "risk", "farm_records", "about"]

list_keys = ["soil_reports", "weather_reports", "crop_recommendations",
             "yield_predictions", "disease_reports", "farming_recommendations", "risk_assessments"]
for lk in list_keys:
    if lk not in st.session_state:
        st.session_state[lk] = []

for key in ["page", "crop_inputs", "yield_inputs", "soil_inputs",
             "weather_inputs", "disease_inputs", "advisor_inputs",
             "crop_results", "yield_result",
             "soil_result", "weather_result", "disease_result", "advisor_result", "risk_result",
             "db_save_triggered", "risk_data"]:
    if key not in st.session_state:
        if key == "page":
            st.session_state[key] = "home"
        elif key == "crop_inputs":
            st.session_state[key] = {"n": 60, "p": 45, "k": 35, "temp": 25.0, "humidity": 70, "ph": 6.5, "rainfall": 150}
        elif key == "yield_inputs":
            st.session_state[key] = {"crop": "Rice", "n": 60, "p": 45, "k": 35, "temp": 25.0, "humidity": 70, "ph": 6.5, "rainfall": 150, "fertilizer": 50, "irrigation": 3}
        elif key == "soil_inputs":
            st.session_state[key] = {"n": 60, "p": 45, "k": 35, "ph": 6.5, "oc": 1.0, "sand": 40, "silt": 30, "clay": 30}
        elif key == "weather_inputs":
            st.session_state[key] = {"temp": 25.0, "humidity": 65, "rainfall": 50, "wind": 10.0, "season": "Monsoon", "condition": "Clear"}
        elif key == "disease_inputs":
            st.session_state[key] = {"temp": 25.0, "humidity": 70, "rainfall": 100, "crop": "Rice"}
        elif key == "advisor_inputs":
            st.session_state[key] = {"crop": "Rice", "n": 60, "p": 45, "k": 35, "temp": 25.0, "humidity": 65, "rainfall": 100, "season": "Monsoon"}
        elif key in ["crop_results", "risk_result"]:
            st.session_state[key] = None
        elif key in ["yield_result", "soil_result", "weather_result", "disease_result", "advisor_result"]:
            st.session_state[key] = None
        elif key == "db_save_triggered":
            st.session_state[key] = False
        elif key == "risk_data":
            st.session_state[key] = {
                "soil": {"quality": None, "score": None, "health_score": None},
                "weather": {"temperature": None, "humidity": None, "rainfall": None, "risk": None},
                "yield": {"predicted_yield": None, "crop": None},
                "disease": {"name": None, "confidence": None, "risk": None},
            }


DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

@st.cache_resource
def get_crop_predictor():
    return CropPredictor()

@st.cache_resource
def get_yield_predictor():
    return YieldPredictor()

def get_soil_analyzer():
    return SoilAnalyzer()

def get_weather_advisor():
    return WeatherAdvisor()

def get_risk_assessor():
    return RiskAssessor()

def get_disease_predictor():
    return DiseasePredictor()

def get_farming_advisor():
    return FarmingAdvisor()

@st.cache_resource
def get_farm_database():
    return FarmDatabase()

def load_csv(filename):
    path = os.path.join(DATA_DIR, filename)
    if os.path.exists(path):
        return pd.read_csv(path)
    return None


def render_bottom_nav():
    current = st.session_state.page
    items = [
        ("home", "🏠", "Home"), ("crop", "🌾", "Crop AI"),
        ("yield", "📈", "Yield"), ("soil", "🌱", "Soil"),
        ("weather", "☁️", "Weather"), ("disease", "🦠", "Disease"),
        ("advisor", "🧑‍🌾", "Advisor"), ("risk", "⚠️", "Risk"),
        ("farm_records", "🗄️", "Farm Rec"), ("about", "ℹ️", "About"),
    ]
    items_html = ""
    for pid, icon, label in items:
        cls = "bnav-item active" if pid == current else "bnav-item"
        items_html += f'<a href="?nav={pid}" class="{cls}"><div class="bnav-icon">{icon}</div><div class="bnav-label">{label}</div></a>'

    st.markdown(f"""<div class="bnav-container">{items_html}</div>""", unsafe_allow_html=True)

    params = st.query_params
    if "nav" in params:
        p = params["nav"]
        if p in NAV_ITEMS and p != current:
            st.session_state.page = p
            st.rerun()


def render_clouds():
    st.markdown("""
    <div class="cloud" style="top:8%;left:-200px;">☁️</div>
    <div class="cloud" style="top:22%;left:-200px;animation-delay:-10s;font-size:35px;">☁️</div>
    <div class="cloud" style="top:5%;left:-200px;animation-delay:-20s;font-size:55px;opacity:0.15;">☁️</div>
    """, unsafe_allow_html=True)


def page_home():
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        st.markdown('<div style="height:30px;"></div>', unsafe_allow_html=True)
        st.markdown("""
        <div style="text-align:center;animation:fadeIn 1.2s ease-out;">
            <div style="font-size:4rem;margin-bottom:8px;animation:float 3s ease-in-out infinite;">🌾</div>
            <h1 class="hero-title"><span class="gradient-text">AgriVerse AI</span></h1>
            <div class="typewriter-wrapper"><div class="typewriter-text" style="color:#94A3B8;">Your Intelligent Farming Companion</div></div>
            <p style="color:#64748B;margin-top:24px;font-size:1.1rem;animation:fadeIn 2s ease-out 2s both;">
                AI-Powered Crop Recommendations · Yield Prediction · Soil Analysis · Weather Advisory · Disease Detection · Farming Advisor
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div style="height:30px;"></div>', unsafe_allow_html=True)

        kpi_cols = st.columns(4)
        with kpi_cols[0]:
            kpi_card("🎯", "98%", "Accuracy", "#00C853")
        with kpi_cols[1]:
            kpi_card("🌱", "11+", "Crops Supported", "#4FC3F7")
        with kpi_cols[2]:
            kpi_card("📊", "6", "AI Modules", "#FFD54F")
        with kpi_cols[3]:
            kpi_card("🌾", "500+", "Data Records", "#00C853")

    crop_res = st.session_state.crop_results
    yield_res = st.session_state.yield_result
    soil_res = st.session_state.soil_result
    weather_res = st.session_state.weather_result
    disease_res = st.session_state.disease_result
    advisor_res = st.session_state.advisor_result

    has_data = any([crop_res, yield_res, soil_res, weather_res, disease_res, advisor_res])

    db = get_farm_database()
    db_summary = db.get_all_tables_summary()
    total_db_records = sum(db_summary.values())

    if has_data:
        st.markdown('<div style="height:20px;"></div>', unsafe_allow_html=True)
        st.markdown("<h2 style='text-align:center;'><span class='gradient-text'>📊 Your Dashboard</span></h2>", unsafe_allow_html=True)
        st.markdown('<div style="height:16px;"></div>', unsafe_allow_html=True)

        dash_cols = st.columns(7)
        with dash_cols[0]:
            if crop_res:
                top = crop_res[0]
                kpi_card("🌾", top["crop"], f"Top Crop ({top['confidence']}%)", "#00C853")
            else:
                kpi_card("🌾", "—", "No recommendation yet", "#64748B")

        with dash_cols[1]:
            if yield_res:
                y_val = yield_res.get("predicted_yield", 0) if isinstance(yield_res, dict) else yield_res[0]
                kpi_card("📈", f"{y_val}", "Tons/Acre", "#4FC3F7")
            else:
                kpi_card("📈", "—", "No prediction yet", "#64748B")

        with dash_cols[2]:
            if soil_res:
                kpi_card("🌱", soil_res["quality_label"], f"Score: {soil_res['quality_score']}/100", "#00C853")
            else:
                kpi_card("🌱", "—", "No analysis yet", "#64748B")

        with dash_cols[3]:
            if weather_res:
                kpi_card("☁️", weather_res["risk_level"], f"Risk: {weather_res['risk_score']}/10", "#FFD54F")
            else:
                kpi_card("☁️", "—", "No advisory yet", "#64748B")

        with dash_cols[4]:
            if disease_res:
                d = disease_res["disease_detected"]
                kpi_card("🦠", d, f"Confidence: {disease_res['confidence']}%", "#FFD54F")
            else:
                kpi_card("🦠", "—", "No disease check yet", "#64748B")

        with dash_cols[5]:
            if advisor_res:
                kpi_card("🧑‍🌾", f"{len(advisor_res.get('priority_actions', []))}", "Priority Actions", "#4FC3F7")
            else:
                kpi_card("🧑‍🌾", "—", "No recommendations yet", "#64748B")

        with dash_cols[6]:
            kpi_card("🗄️", f"{total_db_records}", "DB Records", "#4FC3F7")

        st.markdown('<div style="height:20px;"></div>', unsafe_allow_html=True)

        chart_cols = st.columns(2)
        with chart_cols[0]:
            if crop_res:
                crop_chart_df = pd.DataFrame([
                    {"Crop": r["crop"], "Confidence": f"{r['confidence']}%"}
                    for r in crop_res
                ])
                fig = create_crop_suitability_chart(crop_chart_df)
                display_chart(fig)

        with chart_cols[1]:
            if weather_res:
                fig = create_weather_line_chart()
                display_chart(fig)
            elif soil_res:
                vals = {k: v["value"] / 100 * 100 for k, v in soil_res["nutrients"].items()}
                fig = create_radar_chart({
                    "Nitrogen": soil_res["nutrients"]["Nitrogen"]["value"] / 2,
                    "Phosphorus": soil_res["nutrients"]["Phosphorus"]["value"] / 2,
                    "Potassium": soil_res["nutrients"]["Potassium"]["value"],
                    "pH": soil_res["ph_value"] * 10,
                    "Organic C": soil_res["nutrients"]["Organic Carbon"]["value"] * 50,
                })
                display_chart(fig)

    st.markdown('<div style="height:20px;"></div>', unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center;'><span class='gradient-text'>🚀 Explore Our AI Modules</span></h2>", unsafe_allow_html=True)
    st.markdown('<div style="height:16px;"></div>', unsafe_allow_html=True)

    module_map = [
        ("🌾", "Crop AI", "Smart crop recommendations", "crop", "#00C853"),
        ("📈", "Yield", "Yield predictions", "yield", "#4FC3F7"),
        ("🌱", "Soil", "Soil analysis", "soil", "#00C853"),
        ("☁️", "Weather", "Weather advisory", "weather", "#4FC3F7"),
        ("🦠", "Disease", "Disease detection", "disease", "#FFD54F"),
            ("🧑‍🌾", "Advisor", "Farming recommendations", "advisor", "#4FC3F7"),
        ("⚠️", "Risk", "Risk assessment", "risk", "#FFD54F"),
        ("🗄️", "Farm Rec", "Farm records & storage", "farm_records", "#4FC3F7"),
    ]

    mod_cols = st.columns(8)
    for i, (emoji, label, desc, page_id, color) in enumerate(module_map):
        with mod_cols[i]:
            if st.button(f"{emoji} {label}", key=f"quick_{page_id}", use_container_width=True):
                st.session_state.page = page_id
                st.rerun()

    st.markdown('<div style="height:30px;"></div>', unsafe_allow_html=True)
    st.markdown("<h3 style='text-align:center;'><span class='gradient-text'>Quick Start Guide</span></h3>", unsafe_allow_html=True)
    st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)

    gcols = st.columns(3)
    with gcols[0]:
        st.markdown("""
        <div class="glass-card" style="text-align:center;">
            <div style="font-size:1.5rem;">1️⃣</div>
            <h4 style="margin:8px 0;color:#E2E8F0;">Navigate</h4>
            <p style="color:#94A3B8;font-size:0.85rem;">Tap any module in the bottom navigation</p>
        </div>
        """, unsafe_allow_html=True)
    with gcols[1]:
        st.markdown("""
        <div class="glass-card" style="text-align:center;">
            <div style="font-size:1.5rem;">2️⃣</div>
            <h4 style="margin:8px 0;color:#E2E8F0;">Input Data</h4>
            <p style="color:#94A3B8;font-size:0.85rem;">Enter soil, weather and crop parameters</p>
        </div>
        """, unsafe_allow_html=True)
    with gcols[2]:
        st.markdown("""
        <div class="glass-card" style="text-align:center;">
            <div style="font-size:1.5rem;">3️⃣</div>
            <h4 style="margin:8px 0;color:#E2E8F0;">Get Results</h4>
            <p style="color:#94A3B8;font-size:0.85rem;">Click predict/analyze for AI insights</p>
        </div>
        """, unsafe_allow_html=True)


def page_crop():
    section_header("🌾 Crop Recommendation Engine", "AI-powered crop suggestions based on soil and environmental conditions")

    predictor = get_crop_predictor()

    if not predictor.loaded:
        st.warning("⚠️ Crop recommendation model not found. Please train the model first via the Dataset page.")
        return

    inputs = st.session_state.crop_inputs

    with st.container():
        col_in, col_out = st.columns([1, 1])

        with col_in:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='color:#00C853;'>📝 Input Parameters</h3>", unsafe_allow_html=True)

            inputs["n"] = st.number_input("Nitrogen (mg/kg)", 0, 200, inputs["n"], key="crop_n")
            inputs["p"] = st.number_input("Phosphorus (mg/kg)", 0, 200, inputs["p"], key="crop_p")
            inputs["k"] = st.number_input("Potassium (mg/kg)", 0, 200, inputs["k"], key="crop_k")
            inputs["temp"] = st.number_input("Temperature (°C)", 0.0, 50.0, inputs["temp"], key="crop_temp")
            inputs["humidity"] = st.number_input("Humidity (%)", 0, 100, inputs["humidity"], key="crop_hum")
            inputs["ph"] = st.number_input("Soil pH", 0.0, 14.0, inputs["ph"], key="crop_ph")
            inputs["rainfall"] = st.number_input("Rainfall (mm)", 0, 400, inputs["rainfall"], key="crop_rain")

            if st.button("🌾 Recommend Crop", use_container_width=True, type="primary"):
                with st.spinner("🌱 Analyzing soil and environmental conditions..."):
                    try:
                        results, all_scores = predictor.predict(
                            inputs["n"], inputs["p"], inputs["k"],
                            inputs["temp"], inputs["humidity"],
                            inputs["ph"], inputs["rainfall"]
                        )
                        st.session_state.crop_results = results
                        st.session_state.crop_all_scores = all_scores
                        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        for r in results:
                            st.session_state.crop_recommendations.insert(0, {
                                "timestamp": ts, "crop": r["crop"],
                                "confidence": r["confidence"], "rank": r["rank"],
                                "nitrogen": inputs["n"], "phosphorus": inputs["p"],
                                "potassium": inputs["k"], "temperature": inputs["temp"],
                                "humidity": inputs["humidity"], "ph": inputs["ph"],
                                "rainfall": inputs["rainfall"],
                            })
                        db = get_farm_database()
                        for r in results:
                            db.save_crop_recommendation(r["crop"], r["confidence"], r["rank"], inputs)
                    except Exception as e:
                        st.error(f"Prediction failed: {e}")
            st.markdown('</div>', unsafe_allow_html=True)

        with col_out:
            if predictor.accuracy:
                met_cols = st.columns(2)
                with met_cols[0]:
                    st.metric("Model Accuracy", f"{predictor.accuracy:.1%}")
                with met_cols[1]:
                    st.metric("Supported Crops", len(predictor.get_classes()))

            results = st.session_state.get("crop_results")
            if results:
                st.markdown("### 🏆 Top Recommended Crops")
                rec_cols = st.columns(3)
                for i, r in enumerate(results):
                    with rec_cols[i]:
                        prediction_card(r["rank"], r["crop"], r["confidence"])

                all_scores = st.session_state.get("crop_all_scores", [])
                if all_scores:
                    st.markdown("### 📊 Suitability Chart")
                    fig = create_crop_suitability_chart(pd.DataFrame(all_scores))
                    display_chart(fig)

    if results:
        st.markdown("---")
        top = results[0]
        st.markdown(f"""
        <div class="glass-card">
            <p style="font-size:1.1rem;">
                🌱 <strong>Top Recommendation:</strong>
                <span style="color:#00C853;font-weight:700;">{top['crop']}</span>
                with <strong>{top['confidence']}%</strong> confidence
            </p>
            <p style="color:#94A3B8;margin-top:8px;">
                💧 Ensure adequate irrigation and soil preparation before planting.
                Monitor weather conditions during the growing season for optimal yield.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with st.expander("📖 About the Crop Recommendation Model"):
        st.markdown(f"""
        <div class="glass-card">
            <h4>Model Details</h4>
            <p><strong>Algorithm:</strong> Random Forest Classifier</p>
            <p><strong>Features:</strong> Nitrogen, Phosphorus, Potassium, Temperature, Humidity, pH, Rainfall</p>
            <p><strong>Crops Supported:</strong> {', '.join(sorted(predictor.get_classes()))}</p>
            <p><strong>Accuracy:</strong> {f"{predictor.accuracy:.1%}" if predictor.accuracy else 'N/A'}</p>
        </div>
        """, unsafe_allow_html=True)


def page_yield():
    section_header("📈 Yield Prediction System", "Predict expected crop production in tons per acre")

    predictor = get_yield_predictor()
    inputs = st.session_state.yield_inputs

    with st.container():
        col_in, col_out = st.columns([1, 1])

        with col_in:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='color:#4FC3F7;'>📝 Field Conditions</h3>", unsafe_allow_html=True)

            crops = predictor.get_crops()
            inputs["crop"] = st.selectbox("Select Crop", crops, index=crops.index(inputs["crop"]) if inputs["crop"] in crops else 0, key="yield_crop")
            inputs["n"] = st.number_input("Nitrogen (mg/kg)", 0, 200, inputs["n"], key="yield_n")
            inputs["p"] = st.number_input("Phosphorus (mg/kg)", 0, 200, inputs["p"], key="yield_p")
            inputs["k"] = st.number_input("Potassium (mg/kg)", 0, 200, inputs["k"], key="yield_k")
            inputs["temp"] = st.number_input("Temperature (°C)", 0.0, 50.0, inputs["temp"], key="yield_temp")
            inputs["humidity"] = st.number_input("Humidity (%)", 0, 100, inputs["humidity"], key="yield_hum")
            inputs["ph"] = st.number_input("Soil pH", 0.0, 14.0, inputs["ph"], key="yield_ph")
            inputs["rainfall"] = st.number_input("Rainfall (mm)", 0, 400, inputs["rainfall"], key="yield_rain")

            if st.button("📈 Predict Yield", use_container_width=True, type="primary"):
                with st.spinner("📊 Calculating yield prediction..."):
                    try:
                        y, use_model = predictor.predict(
                            inputs["crop"], inputs["n"], inputs["p"], inputs["k"],
                            inputs["temp"], inputs["humidity"], inputs["ph"], inputs["rainfall"]
                        )
                        yield_risk = "Low" if y >= 5.0 else "Moderate" if y >= 3.0 else "High"
                        st.session_state.yield_result = {"predicted_yield": y, "yield_risk": yield_risk, "use_model": use_model}
                        st.session_state.risk_data["yield"] = {
                            "predicted_yield": y,
                            "crop": inputs["crop"],
                        }
                        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        quality = "Excellent" if y >= 5.5 else "Good" if y >= 3.5 else "Average"
                        st.session_state.yield_predictions.insert(0, {
                            "timestamp": ts, "crop": inputs["crop"],
                            "predicted_yield": y, "quality": quality,
                            "nitrogen": inputs["n"], "phosphorus": inputs["p"],
                            "potassium": inputs["k"], "temperature": inputs["temp"],
                            "humidity": inputs["humidity"], "ph": inputs["ph"],
                            "rainfall": inputs["rainfall"],
                        })
                        db = get_farm_database()
                        db.save_yield_prediction(inputs["crop"], y, quality, inputs)
                    except Exception as e:
                        st.error(f"Prediction failed: {e}")
            st.markdown('</div>', unsafe_allow_html=True)

        with col_out:
            r2, mae = predictor.get_metrics()
            base = predictor.get_base_yield(inputs["crop"])

            met_cols = st.columns(2)
            with met_cols[0]:
                st.metric("Model R²", f"{r2:.4f}" if r2 else "N/A")
            with met_cols[1]:
                st.metric("Base Yield", f"{base} tons/acre")

            result = st.session_state.yield_result
            if result:
                if isinstance(result, dict):
                    y = result.get("predicted_yield", 0)
                    use_model = result.get("use_model", False)
                else:
                    y, use_model = result
                icon = "🌟" if y >= 5.0 else "👍" if y >= 3.5 else "🌱"

                st.markdown(f"""
                <div class="result-box" style="text-align:center;">
                    <div style="font-size:3rem;">{icon}</div>
                    <h1 style="font-size:3.5rem;margin:8px 0;color:#4FC3F7;">{y}</h1>
                    <div style="font-size:1.2rem;color:#4FC3F7;font-weight:600;">Tons / Acre</div>
                    <div style="margin-top:8px;color:#94A3B8;">
                        Expected for <strong style="color:#E2E8F0;">{inputs['crop']}</strong>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                quality = "Excellent" if y >= 5.5 else "Good" if y >= 3.5 else "Average" if y >= 2.0 else "Below Average"
                q_cols = st.columns(3)
                with q_cols[0]:
                    kpi_card("🌟" if quality == "Excellent" else "👍", quality, "Yield Quality", "#00C853")
                with q_cols[1]:
                    kpi_card("🌱", inputs["crop"], "Crop Type", "#4FC3F7")
                with q_cols[2]:
                    kpi_card("📈", f"{y * 2.47:.2f}", "Tons / Hectare", "#FFD54F")

                diff = y - base
                diff_pct = (diff / base) * 100 if base > 0 else 0
                diff_color = "#00C853" if diff >= 0 else "#FF5252"
                st.markdown(f"""
                <div class="glass-card" style="margin-top:16px;">
                    <div style="display:flex;justify-content:space-around;text-align:center;">
                        <div><div style="color:#94A3B8;">Base</div><div style="font-size:1.5rem;font-weight:700;color:#94A3B8;">{base}</div></div>
                        <div style="font-size:2rem;display:flex;align-items:center;">→</div>
                        <div><div style="color:#94A3B8;">Predicted</div><div style="font-size:1.5rem;font-weight:700;color:#4FC3F7;">{y}</div></div>
                        <div style="font-size:2rem;display:flex;align-items:center;">→</div>
                        <div><div style="color:#94A3B8;">Diff</div><div style="font-size:1.5rem;font-weight:700;color:{diff_color};">{diff:+.2f} ({diff_pct:+.1f}%)</div></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)


def page_soil():
    section_header("🌱 Soil Analysis Engine", "Analyze soil quality, nutrient levels, and get actionable farming advice")

    analyzer = get_soil_analyzer()
    inputs = st.session_state.soil_inputs

    with st.container():
        col_in, col_out = st.columns([1, 1])

        with col_in:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='color:#00C853;'>🧪 Soil Test Values</h3>", unsafe_allow_html=True)

            inputs["n"] = st.number_input("Nitrogen (mg/kg)", 0, 200, inputs["n"], key="soil_n", help="Optimal: 40-80")
            inputs["p"] = st.number_input("Phosphorus (mg/kg)", 0, 200, inputs["p"], key="soil_p", help="Optimal: 30-60")
            inputs["k"] = st.number_input("Potassium (mg/kg)", 0, 200, inputs["k"], key="soil_k", help="Optimal: 25-55")
            inputs["ph"] = st.slider("Soil pH", 0.0, 14.0, inputs["ph"], 0.1, key="soil_ph", help="Optimal: 6.5-7.3")
            inputs["oc"] = st.number_input("Organic Carbon (%)", 0.0, 5.0, inputs["oc"], 0.1, key="soil_oc", help="Optimal: 0.5-1.5%")
            inputs["sand"] = st.number_input("Sand (%)", 0, 100, inputs["sand"], key="soil_sand")
            inputs["silt"] = st.number_input("Silt (%)", 0, 100, inputs["silt"], key="soil_silt")
            inputs["clay"] = st.number_input("Clay (%)", 0, 100, inputs["clay"], key="soil_clay")

            if st.button("🔬 Analyze Soil", use_container_width=True, type="primary"):
                with st.spinner("🔬 Analyzing soil sample..."):
                    try:
                        result = analyzer.analyze(
                            inputs["n"], inputs["p"], inputs["k"],
                            inputs["ph"], inputs["oc"],
                            inputs["sand"], inputs["silt"], inputs["clay"]
                        )
                        result["soil_quality"] = result.get("quality_label")
                        result["soil_health_score"] = result.get("health_percentage")
                        qs = result.get("quality_score", 50)
                        result["soil_risk"] = "High" if qs < 40 else "Moderate" if qs < 60 else "Low"
                        st.session_state.soil_result = result
                        st.session_state.risk_data["soil"] = {
                            "quality": result.get("quality_label"),
                            "score": result.get("quality_score"),
                            "health_score": result.get("health_percentage"),
                        }
                        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        st.session_state.soil_reports.insert(0, {
                            "timestamp": ts, "nitrogen": inputs["n"], "phosphorus": inputs["p"],
                            "potassium": inputs["k"], "ph": inputs["ph"], "oc": inputs["oc"],
                            "soil_type": result.get("soil_type"), "quality": result.get("quality_label"),
                            "score": result.get("quality_score"),
                        })
                        db = get_farm_database()
                        db.save_soil_report(result)
                    except Exception as e:
                        st.error(f"Analysis failed: {e}")
            st.markdown('</div>', unsafe_allow_html=True)

        with col_out:
            result = st.session_state.soil_result
            if result:
                oh = result["overall_health"]
                oh_color = "#00C853" if oh == "Healthy" else "#FFD54F"
                oh_icon = "✅" if oh == "Healthy" else "⚠️"

                st.markdown(f"""
                <div class="glass-card">
                    <h3 style="color:#00C853;margin:0 0 12px 0;">🌍 Overall Assessment</h3>
                    <div style="display:flex;justify-content:space-between;padding:6px 0;">
                        <span style="color:#94A3B8;">Soil Type</span>
                        <span style="font-weight:600;">{result['soil_type']}</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:6px 0;">
                        <span style="color:#94A3B8;">Health</span>
                        <span style="font-weight:600;color:{oh_color};">{oh_icon} {oh} ({result['health_percentage']}%)</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:6px 0;">
                        <span style="color:#94A3B8;">Quality</span>
                        <span style="font-weight:600;">{result['quality_label']} ({result['quality_score']}/100)</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:6px 0;">
                        <span style="color:#94A3B8;">Fertility</span>
                        <span style="font-weight:600;">{result['fertility_label']}</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:6px 0;">
                        <span style="color:#94A3B8;">pH</span>
                        <span style="font-weight:600;">{result['ph_value']} - {result['ph_category']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    if result:
        st.markdown("---")
        st.subheader("🧬 Nutrient Analysis")

        nut_cols = st.columns(4)
        nutrients = result["nutrients"]
        for i, (name, info) in enumerate(nutrients.items()):
            with nut_cols[i]:
                nutrient_card(name, info["value"], info["status"])

        chart_cols = st.columns(2)
        with chart_cols[0]:
            fig = create_nutrient_bar_chart(nutrients)
            display_chart(fig)

        with chart_cols[1]:
            fig = create_radar_chart({
                "Nitrogen": min(100, nutrients["Nitrogen"]["value"]),
                "Phosphorus": min(100, nutrients["Phosphorus"]["value"]),
                "Potassium": min(100, nutrients["Potassium"]["value"] * 2),
                "pH": result["ph_value"] * 12,
                "Organic C": nutrients["Organic Carbon"]["value"] * 60,
            })
            display_chart(fig)

        st.markdown("---")
        st.subheader("💡 Recommendations & Suitable Crops")

        rec_cols = st.columns(2)
        with rec_cols[0]:
            st.markdown("#### 📋 Recommendations")
            for rec in result["recommendations"]:
                st.markdown(f"""
                <div class="glass-card" style="padding:10px 16px;margin:6px 0;">
                    <span style="color:#E2E8F0;">{rec}</span>
                </div>
                """, unsafe_allow_html=True)

        with rec_cols[1]:
            st.markdown("#### 🌾 Suitable Crops (by pH)")
            if result["suitable_crops"]:
                for crop in result["suitable_crops"]:
                    st.markdown(f"""
                    <div class="glass-card" style="padding:8px 16px;margin:4px 0;text-align:center;">
                        <span style="color:#00C853;font-weight:600;">🌱 {crop}</span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No crops found suitable for this pH level.")


def page_weather():
    section_header("☁️ Weather Advisory System", "Weather risk assessment, disease prediction, and smart farming recommendations")

    advisor = get_weather_advisor()
    inputs = st.session_state.weather_inputs

    with st.container():
        col_in, col_out = st.columns([1, 1])

        with col_in:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='color:#4FC3F7;'>✍️ Enter Weather Conditions</h3>", unsafe_allow_html=True)

            inp_cols = st.columns(2)
            with inp_cols[0]:
                inputs["season"] = st.selectbox("Season", ["Rabi", "Summer", "Monsoon", "Autumn"],
                                                index=["Rabi", "Summer", "Monsoon", "Autumn"].index(inputs["season"])
                                                if inputs["season"] in ["Rabi", "Summer", "Monsoon", "Autumn"] else 0,
                                                key="wea_season")
            with inp_cols[1]:
                inputs["condition"] = st.selectbox("Weather Condition", ["Clear", "Cloudy", "Rainy", "Stormy", "Hot"],
                                                   index=["Clear", "Cloudy", "Rainy", "Stormy", "Hot"].index(inputs["condition"])
                                                   if inputs["condition"] in ["Clear", "Cloudy", "Rainy", "Stormy", "Hot"] else 0,
                                                   key="wea_cond")

            inp_cols2 = st.columns(4)
            with inp_cols2[0]:
                inputs["temp"] = st.number_input("Temperature (°C)", 0.0, 50.0, inputs["temp"], key="wea_temp")
            with inp_cols2[1]:
                inputs["humidity"] = st.number_input("Humidity (%)", 0, 100, inputs["humidity"], key="wea_hum")
            with inp_cols2[2]:
                inputs["rainfall"] = st.number_input("Rainfall (mm)", 0, 400, inputs["rainfall"], key="wea_rain")
            with inp_cols2[3]:
                inputs["wind"] = st.number_input("Wind Speed (km/h)", 0.0, 50.0, inputs["wind"], key="wea_wind")

            if st.button("🌤️ Get Advisory", use_container_width=True, type="primary"):
                with st.spinner("🌤️ Analyzing weather conditions..."):
                    try:
                        result = advisor.analyze(
                            inputs["temp"], inputs["humidity"], inputs["rainfall"],
                            inputs["wind"], inputs["season"], inputs["condition"]
                        )
                        result["weather_risk"] = result.get("risk_level")
                        st.session_state.weather_result = result
                        st.session_state.risk_data["weather"] = {
                            "temperature": inputs["temp"],
                            "humidity": inputs["humidity"],
                            "rainfall": inputs["rainfall"],
                            "risk": result.get("risk_level"),
                        }
                        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        st.session_state.weather_reports.insert(0, {
                            "timestamp": ts, "temperature": inputs["temp"],
                            "humidity": inputs["humidity"], "rainfall": inputs["rainfall"],
                            "wind": inputs["wind"], "season": inputs["season"],
                            "condition": inputs["condition"],
                            "risk": result.get("risk_level"), "score": result.get("risk_score"),
                        })
                        db = get_farm_database()
                        db.save_weather_report(result, inputs)
                    except Exception as e:
                        st.error(f"Analysis failed: {e}")
            st.markdown('</div>', unsafe_allow_html=True)

        with col_out:
            result = st.session_state.weather_result
            if result:
                st.markdown("### 🌡️ Weather Classification")
                t = result["temperature"]
                h = result["humidity"]
                r = result["rainfall"]
                w = result["wind_speed"]
                wcols = st.columns(2)
                with wcols[0]:
                    weather_class_card("🌡️", f"{t['value']}°C", "Temperature", t["category"])
                    weather_class_card("💧", f"{h['value']}%", "Humidity", h["category"])
                with wcols[1]:
                    weather_class_card("🌧️", f"{r['value']}mm", "Rainfall", r["category"])
                    weather_class_card("💨", f"{w['value']} km/h", "Wind", w["category"])

                st.markdown("### ⚠️ Risk Assessment")
                risk = result["risk_level"]
                risk_card("Weather Risk", risk, result["risk_score"])

                st.markdown(f"""
                <div class="glass-card">
                    <h4 style="color:{'#00C853' if risk=='Low' else '#FFD54F' if risk=='Moderate' else '#FF5252'};margin:0 0 12px 0;">📋 Advisory</h4>
                    <p style="color:#E2E8F0;">{result['advisory']}</p>
                </div>
                """, unsafe_allow_html=True)

    result = st.session_state.weather_result
    if result:
        st.markdown("---")
        st.subheader("🦠 Disease Risk Assessment")

        disease_risks = result.get("disease_risks", [])
        if disease_risks:
            dcols = st.columns(len(disease_risks))
            for i, dr in enumerate(disease_risks):
                with dcols[i]:
                    d_color = "#00C853" if dr["risk"] == "Low" else "#FFD54F" if dr["risk"] == "Moderate" else "#FF5252"
                    d_icon = "✅" if dr["risk"] == "Low" else "⚠️" if dr["risk"] == "Moderate" else "🚨"
                    st.markdown(f"""
                    <div class="glass-card" style="text-align:center;">
                        <div style="font-size:1.5rem;">{d_icon}</div>
                        <div style="font-weight:700;color:#E2E8F0;font-size:0.9rem;">{dr['disease']}</div>
                        <div style="font-size:1.2rem;font-weight:700;color:{d_color};">{dr['risk']}</div>
                        <div style="color:#94A3B8;font-size:0.8rem;">{dr['score']}% risk</div>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.markdown('<div class="glass-card" style="text-align:center;"><div style="font-size:2rem;">✅</div><div style="color:#00C853;font-weight:600;">Low disease risk under current conditions</div></div>', unsafe_allow_html=True)

        st.markdown("---")
        st.subheader("💡 Smart Farming Recommendations")

        for rec in result.get("recommendations", []):
            st.markdown(f'<div class="glass-card" style="padding:10px 16px;margin:6px 0;"><span style="color:#E2E8F0;">{rec}</span></div>', unsafe_allow_html=True)

        st.markdown("---")
        st.subheader("📅 Seasonal Information")

        st.markdown(f"""
        <div class="glass-card">
            <table style="width:100%;">
                <tr><td style="color:#94A3B8;width:40%;">Season</td><td style="font-weight:600;">{result['season']}</td></tr>
                <tr><td style="color:#94A3B8;">Suitable Crops</td><td style="font-weight:600;color:#00C853;">{', '.join(result['suitable_crops'])}</td></tr>
                <tr><td style="color:#94A3B8;">Activity</td><td style="font-weight:600;color:#4FC3F7;">{result['season_activity']}</td></tr>
            </table>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.subheader("📈 Weather Forecast")
        fig = create_weather_line_chart()
        display_chart(fig)


def page_disease():
    section_header("🦠 Crop Disease Prediction System", "Detect crop diseases using environmental conditions and leaf image analysis")

    predictor = get_disease_predictor()
    inputs = st.session_state.disease_inputs

    with st.container():
        col_in, col_out = st.columns([1, 1])

        with col_in:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='color:#FFD54F;'>🌿 Disease Detection Input</h3>", unsafe_allow_html=True)

            inputs["crop"] = st.selectbox("Select Crop", ["Rice", "Wheat", "Maize", "Sugarcane", "Cotton", "Gram", "Barley", "Groundnut", "Soybean", "Turmeric", "Mustard"],
                                          index=["Rice", "Wheat", "Maize", "Sugarcane", "Cotton", "Gram", "Barley", "Groundnut", "Soybean", "Turmeric", "Mustard"].index(inputs["crop"]) if inputs["crop"] in ["Rice", "Wheat", "Maize", "Sugarcane", "Cotton", "Gram", "Barley", "Groundnut", "Soybean", "Turmeric", "Mustard"] else 0,
                                          key="dis_crop")

            st.markdown("<h4 style='color:#94A3B8;margin-top:16px;'>🌡️ Environmental Conditions</h4>", unsafe_allow_html=True)

            col_env1, col_env2, col_env3 = st.columns(3)
            with col_env1:
                inputs["temp"] = st.number_input("Temperature (°C)", 0.0, 50.0, inputs["temp"], key="dis_temp")
            with col_env2:
                inputs["humidity"] = st.number_input("Humidity (%)", 0, 100, inputs["humidity"], key="dis_hum")
            with col_env3:
                inputs["rainfall"] = st.number_input("Rainfall (mm)", 0, 400, inputs["rainfall"], key="dis_rain")

            st.markdown("<h4 style='color:#94A3B8;margin-top:16px;'>📸 Leaf Image (Optional)</h4>", unsafe_allow_html=True)
            uploaded_file = st.file_uploader("Upload a leaf image for AI analysis", type=["jpg", "jpeg", "png"], key="dis_img")

            if st.button("🦠 Analyze Disease Risk", use_container_width=True, type="primary"):
                with st.spinner("🔬 Analyzing disease risk factors..."):
                    try:
                        image_bytes = None
                        if uploaded_file is not None:
                            image_bytes = uploaded_file.getvalue()
                        result = predictor.predict(
                            inputs["temp"], inputs["humidity"], inputs["rainfall"],
                            inputs["crop"], image_bytes
                        )
                        result["disease_name"] = result.get("disease_detected")
                        result["disease_risk"] = result.get("risk_level")
                        st.session_state.disease_result = result
                        st.session_state.risk_data["disease"] = {
                            "name": result.get("disease_detected"),
                            "confidence": result.get("confidence"),
                            "risk": result.get("risk_level"),
                        }
                        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        st.session_state.disease_reports.insert(0, {
                            "timestamp": ts, "crop": inputs["crop"],
                            "disease": result.get("disease_detected"),
                            "confidence": result.get("confidence"),
                            "risk": result.get("risk_level"),
                            "temperature": inputs["temp"], "humidity": inputs["humidity"],
                            "rainfall": inputs["rainfall"],
                        })
                        db = get_farm_database()
                        db.save_disease_report(result, inputs["crop"], inputs)
                    except Exception as e:
                        st.error(f"Analysis failed: {e}")
            st.markdown('</div>', unsafe_allow_html=True)

        with col_out:
            result = st.session_state.disease_result
            if result:
                disease = result["disease_detected"]
                conf = result["confidence"]
                risk = result["risk_level"]

                r_color = {"High": "#FF5252", "Moderate": "#FFD54F", "Low": "#00C853"}
                r_icon = {"High": "🚨", "Moderate": "⚠️", "Low": "✅"}
                color = r_color.get(risk, "#94A3B8")
                icon = r_icon.get(risk, "❓")
                is_healthy = disease == "Healthy"

                if is_healthy:
                    st.markdown(f"""
                    <div class="result-box" style="text-align:center;border-color:#00C853;">
                        <div style="font-size:4rem;">✅</div>
                        <h2 style="color:#00C853;margin:8px 0;">Crop is Healthy</h2>
                        <div style="font-size:1.2rem;color:#94A3B8;">Confidence: {conf}%</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="result-box" style="text-align:center;border-color:{color};">
                        <div style="font-size:4rem;">{icon}</div>
                        <h2 style="color:{color};margin:8px 0;">{disease}</h2>
                        <div style="font-size:1.2rem;color:#94A3B8;">Confidence: {conf}%</div>
                        <div style="font-size:0.9rem;color:#64748B;">Risk Level: {risk}</div>
                    </div>
                    """, unsafe_allow_html=True)

                if result.get("image_analysis") and "error" not in result["image_analysis"] and result["image_analysis"].get("affected_area_pct"):
                    img_res = result["image_analysis"]
                    st.markdown(f"""
                    <div class="glass-card" style="margin-top:12px;text-align:center;">
                        <div style="color:#94A3B8;">Affected Leaf Area</div>
                        <div style="font-size:1.5rem;font-weight:700;color:#FFD54F;">{img_res['affected_area_pct']}%</div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown(f"""
                <div class="glass-card" style="margin-top:12px;">
                    <h4 style="color:#E2E8F0;margin:0 0 8px 0;">📋 Description</h4>
                    <p style="color:#94A3B8;margin:0;">{result.get('description', 'No description available.')}</p>
                </div>
                """, unsafe_allow_html=True)

    if result:
        st.markdown("---")
        st.subheader("🩺 Disease Analysis Details")

        tab_symptoms, tab_treatment, tab_prevention, tab_affected = st.tabs(["🔍 Symptoms", "💊 Treatment", "🛡️ Prevention", "🌾 Affected Crops"])

        with tab_symptoms:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            for symptom in result.get("symptoms", []):
                st.markdown(f'<div style="padding:8px 0;color:#E2E8F0;">⚠️ {symptom}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with tab_treatment:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            for treatment in result.get("treatment", []):
                st.markdown(f'<div style="padding:8px 0;color:#E2E8F0;">💊 {treatment}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with tab_prevention:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            for measure in result.get("prevention", []):
                st.markdown(f'<div style="padding:8px 0;color:#E2E8F0;">🛡️ {measure}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with tab_affected:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            for crop in result.get("crops_affected", []):
                st.markdown(f'<div style="padding:8px 0;color:#E2E8F0;">🌱 {crop}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("---")
        st.subheader("📊 Disease Risk Scores by Environmental Factors")

        all_scores = result.get("all_disease_scores", [])
        if all_scores:
            dcols = st.columns(len(all_scores))
            for i, ds in enumerate(all_scores):
                with dcols[i]:
                    d_color = "#00C853" if ds["risk"] == "Low" else "#FFD54F" if ds["risk"] == "Moderate" else "#FF5252"
                    d_icon = "✅" if ds["risk"] == "Low" else "⚠️" if ds["risk"] == "Moderate" else "🚨"
                    st.markdown(f"""
                    <div class="glass-card" style="text-align:center;">
                        <div style="font-size:1.5rem;">{d_icon}</div>
                        <div style="font-weight:700;color:#E2E8F0;font-size:0.9rem;">{ds['disease']}</div>
                        <div style="font-size:1.2rem;font-weight:700;color:{d_color};">{ds['risk']}</div>
                        <div style="color:#94A3B8;font-size:0.8rem;">{ds['score']}% risk</div>
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown("---")
        st.subheader("📈 Disease Prevalence Data")

        prev_df = predictor.get_disease_prevalence_data()
        if prev_df is not None:
            dist = prev_df["Disease"].value_counts().reset_index()
            dist.columns = ["Disease", "Count"]
            fig = create_disease_bar_chart(dist)
            display_chart(fig)

            st.markdown("### 📋 Dataset Preview")
            st.dataframe(prev_df.head(10), use_container_width=True)
        else:
            st.markdown('<div class="glass-card" style="text-align:center;"><div style="color:#64748B;">Run the disease prediction module first to generate disease prevalence data.</div></div>', unsafe_allow_html=True)

        st.markdown("---")
        st.subheader("🌡️ Environmental Conditions")

        env = result.get("environment", {})
        ecols = st.columns(3)
        with ecols[0]:
            st.metric("Temperature", f"{env.get('temperature', 'N/A')}°C")
        with ecols[1]:
            st.metric("Humidity", f"{env.get('humidity', 'N/A')}%")
        with ecols[2]:
            st.metric("Rainfall", f"{env.get('rainfall', 'N/A')} mm")

        st.markdown("---")
        st.subheader("💡 Smart Recommendations")
        if disease == "Healthy":
            st.markdown("""
            <div class="glass-card">
                <p style="color:#00C853;font-weight:600;">✅ Your crop appears healthy under current conditions.</p>
                <p style="color:#94A3B8;margin-top:8px;">Continue regular monitoring and maintain good agricultural practices to prevent disease outbreaks.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            recs = result.get("treatment", []) + result.get("prevention", [])
            for rec in recs[:5]:
                st.markdown(f'<div class="glass-card" style="padding:10px 16px;margin:6px 0;"><span style="color:#E2E8F0;">💡 {rec}</span></div>', unsafe_allow_html=True)

        with st.expander("📖 About the Disease Prediction Model"):
            st.markdown(f"""
            <div class="glass-card">
                <h4>Model Details</h4>
                <p><strong>Diseases Covered:</strong> {', '.join(predictor.get_diseases())}</p>
                <p><strong>Detection Methods:</strong> Environmental risk analysis + Image-based leaf analysis (OpenCV)</p>
                <p><strong>Environmental Factors:</strong> Temperature, Humidity, Rainfall, Crop Type</p>
                <p><strong>Image Analysis:</strong> HSV color segmentation for disease spot detection</p>
                <p><strong>Accuracy:</strong> {predictor.accuracy:.0%}</p>
            </div>
            """, unsafe_allow_html=True)


def page_advisor():
    section_header("🧑‍🌾 Smart Farming Recommendation Engine", "AI-powered actionable recommendations for fertilizer, irrigation, pest management, crop rotation, and harvest planning")

    advisor = get_farming_advisor()
    inputs = st.session_state.advisor_inputs

    soil_res = st.session_state.soil_result
    weather_res = st.session_state.weather_result
    disease_res = st.session_state.disease_result
    yield_res = st.session_state.yield_result
    crop_res = st.session_state.crop_results

    with st.container():
        col_in, col_out = st.columns([1, 1])

        with col_in:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='color:#4FC3F7;'>📋 Farm Parameters</h3>", unsafe_allow_html=True)

            inputs["crop"] = st.selectbox("Select Crop", ["Rice", "Wheat", "Maize", "Sugarcane", "Cotton", "Gram", "Barley", "Groundnut", "Soybean", "Turmeric", "Mustard"],
                                          index=["Rice", "Wheat", "Maize", "Sugarcane", "Cotton", "Gram", "Barley", "Groundnut", "Soybean", "Turmeric", "Mustard"].index(inputs["crop"]) if inputs["crop"] in ["Rice", "Wheat", "Maize", "Sugarcane", "Cotton", "Gram", "Barley", "Groundnut", "Soybean", "Turmeric", "Mustard"] else 0,
                                          key="adv_crop")
            inputs["season"] = st.selectbox("Season", ["Rabi", "Summer", "Monsoon", "Autumn"],
                                            index=["Rabi", "Summer", "Monsoon", "Autumn"].index(inputs["season"]) if inputs["season"] in ["Rabi", "Summer", "Monsoon", "Autumn"] else 0,
                                            key="adv_season")

            st.markdown("<h4 style='color:#94A3B8;margin-top:12px;'>🌱 Soil Nutrients</h4>", unsafe_allow_html=True)
            nut_cols = st.columns(3)
            with nut_cols[0]:
                inputs["n"] = st.number_input("Nitrogen (mg/kg)", 0, 200, inputs["n"], key="adv_n")
            with nut_cols[1]:
                inputs["p"] = st.number_input("Phosphorus (mg/kg)", 0, 200, inputs["p"], key="adv_p")
            with nut_cols[2]:
                inputs["k"] = st.number_input("Potassium (mg/kg)", 0, 200, inputs["k"], key="adv_k")

            st.markdown("<h4 style='color:#94A3B8;margin-top:12px;'>🌡️ Weather Conditions</h4>", unsafe_allow_html=True)
            wea_cols = st.columns(3)
            with wea_cols[0]:
                inputs["temp"] = st.number_input("Temperature (°C)", 0.0, 50.0, inputs["temp"], key="adv_temp")
            with wea_cols[1]:
                inputs["humidity"] = st.number_input("Humidity (%)", 0, 100, inputs["humidity"], key="adv_hum")
            with wea_cols[2]:
                inputs["rainfall"] = st.number_input("Rainfall (mm)", 0, 400, inputs["rainfall"], key="adv_rain")

            if st.button("🧑‍🌾 Generate Recommendations", use_container_width=True, type="primary"):
                with st.spinner("🧑‍🌾 Generating smart farming recommendations..."):
                    try:
                        detected = None
                        risks = None
                        if disease_res:
                            detected = disease_res.get("disease_detected")
                            risks = disease_res.get("all_disease_scores")
                        result = advisor.generate_all_recommendations(
                            crop=inputs["crop"],
                            n=inputs["n"], p=inputs["p"], k=inputs["k"],
                            temp=inputs["temp"], humidity=inputs["humidity"],
                            rainfall=inputs["rainfall"], season=inputs["season"],
                            disease_detected=detected,
                            disease_risks=risks,
                        )
                        st.session_state.advisor_result = result
                        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        st.session_state.farming_recommendations.insert(0, {
                            "timestamp": ts, "crop": inputs["crop"],
                            "season": inputs["season"],
                            "priority_actions": result.get("priority_actions", []),
                        })
                        db = get_farm_database()
                        db.save_farming_recommendation(result)
                    except Exception as e:
                        st.error(f"Recommendation failed: {e}")
            st.markdown('</div>', unsafe_allow_html=True)

        with col_out:
            result = st.session_state.advisor_result
            if result:
                st.markdown("""
                <div class="glass-card" style="text-align:center;">
                    <div style="font-size:1.5rem;">🎯</div>
                    <h3 style="color:#4FC3F7;margin:4px 0;">Priority Actions</h3>
                </div>
                """, unsafe_allow_html=True)
                for action in result.get("priority_actions", []):
                    st.markdown(f'<div class="glass-card" style="padding:10px 16px;margin:6px 0;border-left:4px solid #FFD54F;"><span style="color:#E2E8F0;">⚡ {action}</span></div>', unsafe_allow_html=True)

                st.markdown("""
                <div class="glass-card" style="margin-top:12px;text-align:center;">
                    <div style="color:#4FC3F7;font-weight:600;">📅 Seasonal Tip</div>
                    <div style="color:#94A3B8;font-size:0.9rem;margin-top:4px;">{tip}</div>
                </div>
                """.format(tip=result.get("seasonal_tip", "")), unsafe_allow_html=True)

    if result:
        st.markdown("---")
        tabs = st.tabs(["💊 Fertilizer", "💧 Irrigation", "🐛 Pest Management", "🔄 Crop Rotation", "🌾 Harvest Planning"])

        with tabs[0]:
            fert = result.get("fertilizer", {})
            st.markdown(f'<div class="glass-card"><h4 style="color:#4FC3F7;">💊 Fertilizer Recommendations for {fert.get("crop", "N/A")}</h4><p style="color:#94A3B8;">{fert.get("notes", "")}</p></div>', unsafe_allow_html=True)
            for rec in fert.get("recommendations", []):
                status_color = "#FFD54F" if rec["status"] == "Deficient" else "#00C853"
                st.markdown(f"""
                <div class="glass-card" style="margin-top:8px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <span style="font-weight:700;color:#E2E8F0;">{rec['nutrient']}</span>
                        <span style="background:{status_color}20;color:{status_color};padding:2px 10px;border-radius:12px;font-size:0.8rem;">{rec['status']} ({rec['current']}/{rec['optimal']})</span>
                    </div>
                    <div style="margin-top:8px;"><span style="color:#94A3B8;">Fertilizer:</span> <span style="color:#E2E8F0;font-weight:600;">{rec['fertilizer']}</span></div>
                    <div><span style="color:#94A3B8;">Rate:</span> <span style="color:#E2E8F0;">{rec['rate']}</span></div>
                    <div><span style="color:#94A3B8;">Timing:</span> <span style="color:#E2E8F0;">{rec['timing']}</span></div>
                    <div style="margin-top:6px;"><span style="color:#94A3B8;">Alternatives:</span> <span style="color:#E2E8F0;">{', '.join(rec['alternatives'])}</span></div>
                </div>
                """, unsafe_allow_html=True)

        with tabs[1]:
            irr = result.get("irrigation", {})
            st.markdown(f"""
            <div class="glass-card">
                <h4 style="color:#4FC3F7;">💧 Irrigation Plan for {irr.get("crop", "N/A")}</h4>
                <div style="margin-top:12px;">
                    <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.05);">
                        <span style="color:#94A3B8;">Method</span><span style="color:#E2E8F0;font-weight:600;">{irr.get("method", "N/A")}</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.05);">
                        <span style="color:#94A3B8;">Frequency</span><span style="color:#E2E8F0;font-weight:600;">{irr.get("frequency", "N/A")}</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.05);">
                        <span style="color:#94A3B8;">Critical Stages</span><span style="color:#E2E8F0;font-weight:600;">{irr.get("critical_stages", "N/A")}</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:8px 0;">
                        <span style="color:#94A3B8;">Adjustment</span><span style="color:#FFD54F;font-weight:600;">{irr.get("adjustment", "N/A")}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with tabs[2]:
            pest = result.get("pest_management", {})
            st.markdown(f"""
            <div class="glass-card">
                <h4 style="color:#4FC3F7;">🐛 Pest Management</h4>
                <p style="color:#FFD54F;font-weight:600;">{pest.get("disease", "No specific pest risk")}</p>
            </div>
            """, unsafe_allow_html=True)
            if pest.get("pests"):
                st.markdown("##### 🦗 Target Pests")
                for p in pest["pests"]:
                    st.markdown(f'<div class="glass-card" style="padding:8px 12px;margin:4px 0;"><span style="color:#E2E8F0;">🔴 {p}</span></div>', unsafe_allow_html=True)
            if pest.get("biological"):
                st.markdown("##### 🌿 Biological Control")
                for b in pest["biological"]:
                    st.markdown(f'<div class="glass-card" style="padding:8px 12px;margin:4px 0;"><span style="color:#00C853;">🌱 {b}</span></div>', unsafe_allow_html=True)
            if pest.get("chemical"):
                st.markdown("##### ⚗️ Chemical Control")
                for c in pest["chemical"]:
                    st.markdown(f'<div class="glass-card" style="padding:8px 12px;margin:4px 0;"><span style="color:#FFD54F;">🧪 {c}</span></div>', unsafe_allow_html=True)
            if pest.get("cultural"):
                st.markdown("##### 🏡 Cultural Practices")
                st.markdown(f'<div class="glass-card" style="padding:8px 12px;margin:4px 0;"><span style="color:#4FC3F7;">📋 {pest["cultural"]}</span></div>', unsafe_allow_html=True)

        with tabs[3]:
            rot = result.get("crop_rotation", {})
            st.markdown(f"""
            <div class="glass-card">
                <h4 style="color:#4FC3F7;">🔄 Crop Rotation Advice for {result.get("crop", "N/A")}</h4>
                <div style="margin-top:12px;">
                    <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.05);">
                        <span style="color:#94A3B8;">Good Predecessors</span>
                        <span style="color:#00C853;font-weight:600;">{', '.join(rot.get("good_predecessors", []))}</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.05);">
                        <span style="color:#94A3B8;">Avoid After</span>
                        <span style="color:#FF5252;font-weight:600;">{', '.join(rot.get("avoid_after", []))}</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:8px 0;">
                        <span style="color:#94A3B8;">Rest Period</span>
                        <span style="color:#FFD54F;font-weight:600;">{rot.get("rest_period", "N/A")}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("""
            <div class="glass-card" style="margin-top:8px;">
                <h5 style="color:#E2E8F0;">📋 Crop Rotation Principles</h5>
                <p style="color:#94A3B8;">• Follow legumes after heavy feeders like cereals<br>
                • Avoid planting same family crops consecutively<br>
                • Include deep-rooted crops to improve soil structure<br>
                • Use green manure crops to replenish soil nitrogen</p>
            </div>
            """, unsafe_allow_html=True)

        with tabs[4]:
            hv = result.get("harvest_planning", {})
            st.markdown(f"""
            <div class="glass-card">
                <h4 style="color:#4FC3F7;">🌾 Harvest Plan for {hv.get("crop", "N/A")}</h4>
                <div style="margin-top:12px;">
                    <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.05);">
                        <span style="color:#94A3B8;">Crop Duration</span><span style="color:#E2E8F0;font-weight:600;">{hv.get("duration", "N/A")}</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.05);">
                        <span style="color:#94A3B8;">Harvest Window</span><span style="color:#FFD54F;font-weight:600;">{hv.get("harvest_window", "N/A")}</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.05);">
                        <span style="color:#94A3B8;">Method</span><span style="color:#E2E8F0;font-weight:600;">{hv.get("method", "N/A")}</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.05);">
                        <span style="color:#94A3B8;">Storage</span><span style="color:#E2E8F0;font-weight:600;">{hv.get("storage", "N/A")}</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;padding:8px 0;">
                        <span style="color:#94A3B8;">Season Note</span><span style="color:#4FC3F7;font-weight:600;">{hv.get("season_note", "N/A")}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("---")
            harvested_crop = result.get("crop", "N/A")
            st.subheader("📊 Estimated Harvest Timeline")
            st.markdown(f"""
            <div class="glass-card" style="text-align:center;">
                <div style="display:flex;justify-content:space-around;align-items:center;">
                    <div>
                        <div style="font-size:2rem;">🌱</div>
                        <div style="color:#94A3B8;">Sowing</div>
                        <div style="color:#E2E8F0;font-weight:600;">Today</div>
                    </div>
                    <div style="font-size:1.5rem;color:#64748B;">━━━➤</div>
                    <div>
                        <div style="font-size:2rem;">🌿</div>
                        <div style="color:#94A3B8;">Growth</div>
                        <div style="color:#E2E8F0;font-weight:600;">{hv.get("duration", "N/A")}</div>
                    </div>
                    <div style="font-size:1.5rem;color:#64748B;">━━━➤</div>
                    <div>
                        <div style="font-size:2rem;">🌾</div>
                        <div style="color:#94A3B8;">Harvest</div>
                        <div style="color:#00C853;font-weight:600;">Ready!</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)


def page_risk():
    section_header("⚠️ Risk Assessment Center", "Comprehensive risk analysis across 6 dimensions: soil, weather, yield, disease, water, and market")

    assessor = get_risk_assessor()

    soil_result = st.session_state.soil_result
    weather_result = st.session_state.weather_result
    yield_result = st.session_state.yield_result
    disease_result = st.session_state.disease_result

    modules_done = []
    if soil_result is not None:
        modules_done.append("Soil")
    if weather_result is not None:
        modules_done.append("Weather")
    if yield_result is not None:
        modules_done.append("Yield")
    if disease_result is not None:
        modules_done.append("Disease")

    if soil_result:
        soil_res = soil_result
    else:
        soil_res = {
            "quality_label": "Moderate", "quality_score": 65,
            "health_percentage": 70, "nutrients": {},
            "ph_value": 6.5, "ph_category": "Neutral",
            "soil_type": "Loamy", "fertility_label": "Moderate",
            "overall_health": "Moderate",
            "recommendations": []
        }

    if weather_result:
        wea_res = weather_result
    else:
        wea_res = {
            "temperature": {"value": 28.0, "category": "Warm"},
            "humidity": {"value": 65, "category": "Moderate"},
            "rainfall": {"value": 80, "category": "Moderate"},
            "wind_speed": {"value": 10, "category": "Light"},
            "risk_level": "Moderate",
            "risk_score": 50,
            "risk_factors": [], "advisory": "", "disease_risks": []
        }

    if disease_result:
        dis_res = disease_result
    else:
        dis_res = {"disease_detected": "Healthy", "confidence": 0, "risk_level": "Low", "description": ""}

    if isinstance(yield_result, dict):
        y_val = yield_result.get("predicted_yield", 3.5)
        crop_n = st.session_state.yield_inputs.get("crop", "Rice")
    elif isinstance(yield_result, (list, tuple)) and len(yield_result) >= 1:
        y_val = yield_result[0]
        crop_n = st.session_state.yield_inputs.get("crop", "Rice")
    else:
        y_val = 3.5
        crop_n = "Rice"

    soil_risk, soil_score, soil_factors = assessor.assess_soil_risk(soil_res)
    weather_level, weather_score, weather_factors = assessor.assess_weather_risk(wea_res)
    yield_level, yield_score, yield_factors = assessor.assess_yield_risk(y_val, crop_n)
    disease_level, disease_score, disease_factors = assessor.assess_disease_risk(dis_res)

    wea_r_val = wea_res.get("rainfall", {})
    wea_t_val = wea_res.get("temperature", {})
    if isinstance(wea_r_val, dict):
        rainfall_val = wea_r_val.get("value", 80)
    else:
        rainfall_val = wea_r_val
    if isinstance(wea_t_val, dict):
        temp_val = wea_t_val.get("value", 28.0)
    else:
        temp_val = wea_t_val

    water_level, water_score, water_factors = assessor.assess_water_risk(rainfall_val, temp_val, crop_n)
    market_level, market_score, market_factors = assessor.assess_market_risk(crop_n, y_val, "Monsoon")

    if not modules_done:
        st.markdown('<div class="glass-card" style="text-align:center;padding:24px;margin-bottom:16px;"><div style="font-size:2rem;margin-bottom:8px;">🌾</div><div style="color:#94A3B8;font-size:1.05rem;">Run Soil, Weather, Yield, or Disease analysis to generate risk insights.</div></div>', unsafe_allow_html=True)

    overall_level, overall_score, risk_details = assessor.assess_overall_risk(
        soil_risk, weather_level, yield_level,
        disease_level, water_level, market_level
    )

    if modules_done:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state.risk_assessments.insert(0, {
            "timestamp": ts, "overall_level": overall_level,
            "overall_score": overall_score,
            "soil_risk": soil_risk, "weather_risk": weather_level,
            "yield_risk": yield_level, "disease_risk": disease_level,
            "water_risk": water_level, "market_risk": market_level,
        })
        db = get_farm_database()
        db.save_risk_assessment(overall_level, overall_score, risk_details)

    st.markdown("---")
    st.subheader("📊 Overall Farm Risk")

    risk_cols = st.columns([1, 1])

    with risk_cols[0]:
        o_color = {"Low": "#00C853", "Moderate": "#FFD54F", "High": "#FF5252", "Unknown": "#94A3B8"}
        o_icon = {"Low": "🟢", "Moderate": "🟠", "High": "🔴", "Unknown": "⚪"}
        color = o_color.get(overall_level, "#94A3B8")
        icon = o_icon.get(overall_level, "⚪")

        st.markdown(f"""
        <div class="glass-card" style="text-align:center;border:3px solid {color};">
            <div style="font-size:4rem;">{icon}</div>
            <div style="font-size:2.5rem;font-weight:800;color:{color};">{overall_level}</div>
            <div style="color:#94A3B8;">Overall Farm Risk</div>
            <div style="color:#64748B;font-size:0.85rem;">Score: {overall_score}/100</div>
        </div>
        """, unsafe_allow_html=True)

    with risk_cols[1]:
        st.markdown("### Risk Breakdown")
        det_cols = st.columns(3)
        for i, rd_item in enumerate(risk_details[:3]):
            with det_cols[i]:
                risk_card(rd_item["category"], rd_item["level"], 0)

    st.markdown("---")
    st.subheader("🔍 Detailed Risk Analysis")

    risk_tabs = st.tabs(["🌱 Soil", "☁️ Weather", "📈 Yield", "🦠 Disease", "💧 Water", "💰 Market"])

    with risk_tabs[0]:
        risk_card("Soil Risk", soil_risk, soil_score)
        for f in soil_factors:
            st.markdown(f'<div class="glass-card" style="padding:8px 12px;margin:4px 0;"><span style="color:#FFD54F;">⚠️</span> <span style="color:#E2E8F0;">{f}</span></div>', unsafe_allow_html=True)

    with risk_tabs[1]:
        risk_card("Weather Risk", weather_level, weather_score)
        for f in weather_factors:
            st.markdown(f'<div class="glass-card" style="padding:8px 12px;margin:4px 0;"><span style="color:#FFD54F;">⚠️</span> <span style="color:#E2E8F0;">{f}</span></div>', unsafe_allow_html=True)

    with risk_tabs[2]:
        risk_card("Yield Risk", yield_level, yield_score)
        for f in yield_factors:
            st.markdown(f'<div class="glass-card" style="padding:8px 12px;margin:4px 0;"><span style="color:#FFD54F;">⚠️</span> <span style="color:#E2E8F0;">{f}</span></div>', unsafe_allow_html=True)

    with risk_tabs[3]:
        risk_card("Disease Risk", disease_level, disease_score)
        for f in disease_factors:
            st.markdown(f'<div class="glass-card" style="padding:8px 12px;margin:4px 0;"><span style="color:#FFD54F;">⚠️</span> <span style="color:#E2E8F0;">{f}</span></div>', unsafe_allow_html=True)

    with risk_tabs[4]:
        risk_card("Water Risk", water_level, water_score)
        for f in water_factors:
            st.markdown(f'<div class="glass-card" style="padding:8px 12px;margin:4px 0;"><span style="color:#FFD54F;">⚠️</span> <span style="color:#E2E8F0;">{f}</span></div>', unsafe_allow_html=True)

    with risk_tabs[5]:
        risk_card("Market Risk", market_level, market_score)
        for f in market_factors:
            st.markdown(f'<div class="glass-card" style="padding:8px 12px;margin:4px 0;"><span style="color:#FFD54F;">⚠️</span> <span style="color:#E2E8F0;">{f}</span></div>', unsafe_allow_html=True)

    st.markdown("---")

    chart_cols = st.columns(2)
    with chart_cols[0]:
        fig = create_risk_pie_chart(soil_risk, weather_level, yield_level)
        display_chart(fig)

    with chart_cols[1]:
        safety_val = 100 - overall_score
        fig = create_gauge_chart(safety_val, "Farm Safety Score", 100, "#00C853")
        display_chart(fig)


def page_farm_records():
    section_header("🗄️ Farm Records", "View, export, and manage all your farm data in one place")

    db = get_farm_database()
    db_summary = db.get_all_tables_summary()
    total_db_records = sum(db_summary.values())

    session_counts = {
        "soil_reports": len(st.session_state.soil_reports),
        "crop_recommendations": len(st.session_state.crop_recommendations),
        "yield_predictions": len(st.session_state.yield_predictions),
        "disease_reports": len(st.session_state.disease_reports),
        "weather_reports": len(st.session_state.weather_reports),
        "farming_recommendations": len(st.session_state.farming_recommendations),
        "risk_assessments": len(st.session_state.risk_assessments),
    }
    total_session = sum(session_counts.values())

    col_info, col_actions = st.columns([2, 1])

    with col_info:
        farm_info = db.get_farm_info()
        st.markdown(f"""
        <div class="glass-card">
            <h4 style="color:#4FC3F7;">🏡 {farm_info.get('farm_name', 'My Farm')}</h4>
            <div style="display:flex;justify-content:space-between;padding:6px 0;">
                <span style="color:#94A3B8;">Location</span><span style="font-weight:600;">{farm_info.get('location', 'Not set')}</span>
            </div>
            <div style="display:flex;justify-content:space-between;padding:6px 0;">
                <span style="color:#94A3B8;">Area</span><span style="font-weight:600;">{farm_info.get('area_hectares', 1.0)} hectares</span>
            </div>
            <div style="display:flex;justify-content:space-between;padding:6px 0;">
                <span style="color:#94A3B8;">Soil Type</span><span style="font-weight:600;">{farm_info.get('soil_type', 'Not set')}</span>
            </div>
            <div style="display:flex;justify-content:space-between;padding:6px 0;">
                <span style="color:#94A3B8;">DB Records</span><span style="font-weight:700;color:#00C853;">{total_db_records}</span>
            </div>
            <div style="display:flex;justify-content:space-between;padding:6px 0;">
                <span style="color:#94A3B8;">Session Records</span><span style="font-weight:700;color:#4FC3F7;">{total_session}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_actions:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<h4 style='color:#4FC3F7;'>⚙️ Farm Settings</h4>", unsafe_allow_html=True)
        with st.expander("✏️ Edit Farm Info"):
            name = st.text_input("Farm Name", value=farm_info.get("farm_name", ""), key="db_name")
            loc = st.text_input("Location", value=farm_info.get("location", ""), key="db_loc")
            area = st.number_input("Area (hectares)", 0.1, 1000.0, float(farm_info.get("area_hectares", 1.0)), key="db_area")
            soil = st.text_input("Soil Type", value=farm_info.get("soil_type", ""), key="db_soil")
            if st.button("💾 Save", key="db_save_farm"):
                db.update_farm_info(name, loc, area, soil)
                st.success("Farm info updated!")
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("📊 Record Counts")

    table_info = [
        ("soil_reports", "🌱 Soil Reports", "Nutrient analysis"),
        ("crop_recommendations", "🌾 Crop Recommendations", "AI crop suggestions"),
        ("yield_predictions", "📈 Yield Predictions", "Production estimates"),
        ("disease_reports", "🦠 Disease Reports", "Disease detection"),
        ("weather_reports", "☁️ Weather Reports", "Weather risk analysis"),
        ("farming_recommendations", "🧑‍🌾 Farming Recommendations", "Smart advisory"),
        ("risk_assessments", "⚠️ Risk Assessments", "Farm risk evaluations"),
    ]

    tcols = st.columns(4)
    for i, (key, label, desc) in enumerate(table_info):
        with tcols[i % 4]:
            db_cnt = db_summary.get(key, 0)
            ss_cnt = session_counts.get(key, 0)
            total = max(db_cnt, ss_cnt)
            st.markdown(f"""
            <div class="glass-card" style="text-align:center;">
                <div style="font-size:1.5rem;">{label.split()[0]}</div>
                <div style="font-size:1.8rem;font-weight:800;color:#4FC3F7;">{total}</div>
                <div style="color:#94A3B8;font-size:0.8rem;">{label.split(' ', 1)[1] if ' ' in label else label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("📋 Latest Records")

    tab_labels = ["🌱 Soil", "🌾 Crops", "📈 Yield", "🦠 Disease", "☁️ Weather", "🧑‍🌾 Advisor", "⚠️ Risk"]
    tabs = st.tabs(tab_labels)

    all_records = [
        ("soil_reports", st.session_state.soil_reports, ["timestamp", "soil_type", "quality", "score"]),
        ("crop_recommendations", st.session_state.crop_recommendations, ["timestamp", "crop", "confidence", "rank"]),
        ("yield_predictions", st.session_state.yield_predictions, ["timestamp", "crop", "predicted_yield", "quality"]),
        ("disease_reports", st.session_state.disease_reports, ["timestamp", "crop", "disease", "confidence", "risk"]),
        ("weather_reports", st.session_state.weather_reports, ["timestamp", "temperature", "humidity", "rainfall", "risk"]),
        ("farming_recommendations", st.session_state.farming_recommendations, ["timestamp", "crop", "season"]),
        ("risk_assessments", st.session_state.risk_assessments, ["timestamp", "overall_level", "overall_score"]),
    ]

    for tab_idx, (key, records, cols) in enumerate(all_records):
        with tabs[tab_idx]:
            if records:
                display = []
                for rec in records[:20]:
                    row = {c: rec.get(c, "") for c in cols}
                    display.append(row)
                st.dataframe(pd.DataFrame(display), use_container_width=True)
            else:
                db_df = db.get_soil_reports(5) if key == "soil_reports" else \
                        db.get_crop_recommendations(5) if key == "crop_recommendations" else \
                        db.get_yield_predictions(5) if key == "yield_predictions" else \
                        db.get_disease_reports(5) if key == "disease_reports" else \
                        db.get_weather_reports(5) if key == "weather_reports" else \
                        db.get_farming_recommendations(5) if key == "farming_recommendations" else \
                        db.get_risk_assessments(5)
                if db_df is not None and len(db_df) > 0:
                    display = db_df.drop(columns=["id", "record_id"], errors="ignore")
                    st.dataframe(display, use_container_width=True)
                else:
                    st.markdown(f'<div class="glass-card" style="text-align:center;"><div style="color:#64748B;">No records yet. Run the corresponding module to generate data.</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("💾 Export Farm Records")

    exp1, exp2, exp3, exp4 = st.columns(4)
    with exp1:
        if st.button("📥 Export as CSV", use_container_width=True, key="exp_csv"):
            with st.spinner("Exporting as CSV..."):
                paths = db.export_to_csv("all")
                if paths:
                    combined = {}
                    for t, p in paths.items():
                        if os.path.exists(p):
                            combined[t] = p
                    combined["session_records"] = os.path.join(DATA_DIR, "session_records.json")
                    with open(combined["session_records"], "w") as f:
                        json.dump({k: st.session_state[k] for k in list_keys}, f, indent=2, default=str)
                    st.success("CSV exported to: " + ", ".join(combined.keys()))
                else:
                    st.warning("No database records to export.")
    with exp2:
        if st.button("📥 Export as Excel", use_container_width=True, key="exp_xlsx"):
            with st.spinner("Exporting as Excel..."):
                try:
                    import openpyxl
                    xlsx_path = os.path.join(DATA_DIR, "agriverse_export.xlsx")
                    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
                        for key in list_keys:
                            records = st.session_state.get(key, [])
                            if records:
                                df = pd.DataFrame(records)
                                df.to_excel(writer, sheet_name=key[:31], index=False)
                            else:
                                try:
                                    db_df = pd.read_sql(f"SELECT * FROM {key}", db.conn)
                                    if len(db_df) > 0:
                                        db_df.to_excel(writer, sheet_name=key[:31], index=False)
                                except:
                                    pass
                    st.success(f"Excel exported → {xlsx_path}")
                except ImportError:
                    st.warning("openpyxl not installed. Run: pip install openpyxl")
    with exp3:
        if st.button("📥 Export as JSON", use_container_width=True, key="exp_json"):
            with st.spinner("Exporting as JSON..."):
                json_path = os.path.join(DATA_DIR, "agriverse_export.json")
                export_data = {}
                for key in list_keys:
                    records = st.session_state.get(key, [])
                    if records:
                        export_data[key] = records
                    else:
                        try:
                            df = pd.read_sql(f"SELECT * FROM {key}", db.conn)
                            if len(df) > 0:
                                export_data[key] = df.to_dict(orient="records")
                        except:
                            pass
                with open(json_path, "w") as f:
                    json.dump(export_data, f, indent=2, default=str)
                st.success(f"JSON exported → {json_path}")
    with exp4:
        if st.button("🗑️ Clear All Records", use_container_width=True, key="clear_all"):
            for key in list_keys:
                st.session_state[key] = []
                db.clear_table(key)
            st.success("✅ All records cleared from session and database.")
            st.rerun()

    st.markdown("---")
    st.subheader("💡 Quick Save Current Session")

    if st.button("💾 Save All Current Results to Database", use_container_width=True, type="primary"):
        saved = []

        if st.session_state.soil_result:
            db.save_soil_report(st.session_state.soil_result)
            saved.append("Soil Report")

        if st.session_state.crop_results:
            for r in st.session_state.crop_results:
                db.save_crop_recommendation(r["crop"], r["confidence"], r["rank"], st.session_state.crop_inputs)
            saved.append("Crop Recommendations")

        if st.session_state.yield_result:
            if isinstance(st.session_state.yield_result, dict):
                y = st.session_state.yield_result.get("predicted_yield", 0)
            else:
                y, _ = st.session_state.yield_result
            quality = "Excellent" if y >= 5.5 else "Good" if y >= 3.5 else "Average"
            db.save_yield_prediction(
                st.session_state.yield_inputs.get("crop", "Rice"),
                y, quality, st.session_state.yield_inputs
            )
            saved.append("Yield Prediction")

        if st.session_state.disease_result:
            db.save_disease_report(
                st.session_state.disease_result,
                st.session_state.disease_inputs.get("crop", "Rice"),
                st.session_state.disease_inputs
            )
            saved.append("Disease Report")

        if st.session_state.weather_result:
            db.save_weather_report(
                st.session_state.weather_result,
                st.session_state.weather_inputs
            )
            saved.append("Weather Report")

        if st.session_state.advisor_result:
            db.save_farming_recommendation(st.session_state.advisor_result)
            saved.append("Farming Recommendations")

        if saved:
            st.success(f"✅ Saved: {', '.join(saved)}")
            st.rerun()
        else:
            st.info("No results to save. Run some modules first.")


def page_about():
    section_header("ℹ️ About AgriVerse AI", "AI Smart Agriculture Advisory & Crop Intelligence System")

    st.markdown("""
    <div class="glass-card" style="margin-bottom:20px;">
        <h3 style="color:#00C853;">🌾 Project Overview</h3>
        <p style="color:#E2E8F0;line-height:1.8;">
            An AI-powered Agriculture Advisory System that recommends suitable crops based on soil and environmental conditions,
            predicts crop yield, analyzes soil quality, provides weather-based farming suggestions, and assesses potential risks.
        </p>
    </div>
    """, unsafe_allow_html=True)

    tech_cols = st.columns(5)
    tech_data = [
        ("🧠", "Machine Learning", "Random Forest models for crop and yield prediction with 97%+ accuracy"),
        ("🌐", "Weather Analysis", "Weather-based risk assessment and smart farming advisories"),
        ("🦠", "Disease Detection", "OpenCV-based leaf image analysis and environmental disease risk assessment"),
        ("🧑‍🌾", "Farming Advisor", "Comprehensive recommendations for fertilizer, irrigation, pest management, crop rotation & harvest planning"),
        ("📊", "Data Analytics", "Soil nutrient analysis, pH assessment, and fertility scoring with Plotly visualization"),
    ]
    for i, (icon, title, desc) in enumerate(tech_data):
        with tech_cols[i]:
            st.markdown(f"""
            <div class="glass-card" style="text-align:center;">
                <div style="font-size:2rem;">{icon}</div>
                <h4 style="color:#E2E8F0;">{title}</h4>
                <p style="color:#94A3B8;font-size:0.85rem;">{desc}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("""
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:20px;">
        <div class="glass-card" style="text-align:center;">
            <div style="font-size:1.5rem;">✅</div>
            <div style="font-weight:600;color:#E2E8F0;font-size:0.9rem;">Crop Recommendation</div>
        </div>
        <div class="glass-card" style="text-align:center;">
            <div style="font-size:1.5rem;">✅</div>
            <div style="font-weight:600;color:#E2E8F0;font-size:0.9rem;">Yield Prediction</div>
        </div>
        <div class="glass-card" style="text-align:center;">
            <div style="font-size:1.5rem;">✅</div>
            <div style="font-weight:600;color:#E2E8F0;font-size:0.9rem;">Soil Analysis</div>
        </div>
        <div class="glass-card" style="text-align:center;">
            <div style="font-size:1.5rem;">✅</div>
            <div style="font-weight:600;color:#E2E8F0;font-size:0.9rem;">Weather Advisory</div>
        </div>
        <div class="glass-card" style="text-align:center;">
            <div style="font-size:1.5rem;">✅</div>
            <div style="font-weight:600;color:#E2E8F0;font-size:0.9rem;">Disease Detection</div>
        </div>
        <div class="glass-card" style="text-align:center;">
            <div style="font-size:1.5rem;">✅</div>
            <div style="font-weight:600;color:#E2E8F0;font-size:0.9rem;">Farming Advisor</div>
        </div>
        <div class="glass-card" style="text-align:center;">
            <div style="font-size:1.5rem;">✅</div>
            <div style="font-weight:600;color:#E2E8F0;font-size:0.9rem;">Risk Assessment</div>
        </div>
        <div class="glass-card" style="text-align:center;">
            <div style="font-size:1.5rem;">✅</div>
            <div style="font-weight:600;color:#E2E8F0;font-size:0.9rem;">Farm Records</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div style="height:20px;"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="glass-card" style="text-align:center;">
        <div style="font-size:1.5rem;">🌾</div>
        <h4 style="color:#00C853;">AgriVerse AI v2.0</h4>
        <p style="color:#64748B;font-size:0.85rem;">
            AI-Powered Smart Agriculture Advisory System<br>
            Built with Streamlit · Scikit-learn · Pandas · Plotly
        </p>
    </div>
    """, unsafe_allow_html=True)


render_clouds()

page_map = {
    "home": page_home,
    "crop": page_crop,
    "yield": page_yield,
    "soil": page_soil,
    "weather": page_weather,
    "disease": page_disease,
    "advisor": page_advisor,
    "risk": page_risk,
    "farm_records": page_farm_records,
    "about": page_about,
}

current_page = st.session_state.page
page_fn = page_map.get(current_page, page_home)
page_fn()

render_bottom_nav()
