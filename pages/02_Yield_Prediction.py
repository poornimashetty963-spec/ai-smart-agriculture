import streamlit as st
import os, sys, joblib, pandas as pd
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from shared import apply_custom_css, page_header, sidebar_footer

st.set_page_config(page_title="Yield Prediction - AgriVerse AI", page_icon="📊", layout="wide")
apply_custom_css()

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
CROP_FEATURES = ['Nitrogen', 'Phosphorus', 'Potassium', 'Temperature', 'Humidity', 'pH', 'Rainfall']
CROP_BASE_YIELD = {
    "Rice": 5.0, "Wheat": 4.2, "Maize": 3.8, "Sugarcane": 6.5, "Cotton": 3.0,
    "Gram": 2.2, "Barley": 2.8, "Groundnut": 3.5, "Soybean": 3.2, "Turmeric": 4.0, "Mustard": 2.5
}

page_header("📊 Module 6: Yield Prediction System", "Predict expected crop production in tons per acre", "📊")

model_path = os.path.join(MODEL_DIR, "yield_prediction.pkl")
model_loaded = False
model = None
feature_names = None
r2 = None
mae = None

if os.path.exists(model_path):
    try:
        model_data = joblib.load(model_path)
        model = model_data["model"]
        feature_names = model_data["feature_names"]
        r2 = model_data.get("r2", 0)
        mae = model_data.get("mae", 0)
        model_loaded = True
    except Exception as e:
        st.error(f"Error loading model: {e}")

if not model_loaded:
    st.warning("⚠️ Yield prediction model not found. Train it below to enable predictions.")
    if st.button("🚀 Train Yield Prediction Model", use_container_width=True, type="primary"):
        with st.spinner("Training model..."):
            from src.module6_yield_prediction import load_data, generate_yield_target, prepare_features, train_model, save_model
            crop_df, soil_df = load_data()
            df = generate_yield_target(crop_df)
            X, y, fnames = prepare_features(df)
            model, r2, mae, rmse = train_model(X, y)
            save_model(model, fnames, r2, mae, rmse)
            st.cache_data.clear()
        st.success(f"Model trained! R² Score: {r2:.4f}, MAE: {mae:.3f} tons/acre")
        st.rerun()

if model_loaded and model is not None:
    with st.sidebar:
        st.markdown("<h3 style='color: #4FC3F7;'>📊 Input Parameters</h3>", unsafe_allow_html=True)
        crop = st.selectbox("Select Crop", list(CROP_BASE_YIELD.keys()))
        n = st.number_input("Nitrogen (mg/kg)", 0, 200, 60)
        p = st.number_input("Phosphorus (mg/kg)", 0, 200, 45)
        k = st.number_input("Potassium (mg/kg)", 0, 200, 35)
        temp = st.number_input("Temperature (°C)", 0.0, 50.0, 25.0)
        humidity = st.number_input("Humidity (%)", 0, 100, 70)
        ph = st.number_input("Soil pH", 0.0, 14.0, 6.5)
        rainfall = st.number_input("Rainfall (mm)", 0, 400, 150)
        predict_btn = st.button("📈 Predict Yield", use_container_width=True)
    sidebar_footer()

    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader("📝 Field Conditions")
        input_data = {
            "Crop": crop, "Nitrogen": n, "Phosphorus": p, "Potassium": k,
            "Temperature": temp, "Humidity": humidity, "pH": ph, "Rainfall": rainfall
        }
        st.dataframe(pd.DataFrame([input_data]), use_container_width=True, hide_index=True)
    with col2:
        st.metric("Model R² Score", f"{r2:.4f}")
        st.metric("MAE", f"{mae:.3f} tons/acre")
        base_yield = CROP_BASE_YIELD.get(crop, 3.0)
        st.metric("Base Yield", f"{base_yield} tons/acre")

    if predict_btn:
        with st.spinner("📊 Calculating yield prediction..."):
            row_dict = {}
            for f in CROP_FEATURES:
                row_dict[f] = input_data[f]
            known_crops = sorted(CROP_BASE_YIELD.keys())
            for c in known_crops[1:]:
                row_dict[f'Crop_{c}'] = 1 if c == crop else 0
            input_df = pd.DataFrame([row_dict])
            input_df = input_df.reindex(columns=feature_names, fill_value=0)
            prediction = model.predict(input_df)[0]
            predicted = round(prediction, 2)

            yield_risk = "Low" if predicted >= 5.0 else "Moderate" if predicted >= 3.0 else "High"
            st.session_state["yield_result"] = {"predicted_yield": predicted, "yield_risk": yield_risk, "use_model": True}
            st.session_state["risk_data"] = st.session_state.get("risk_data", {})
            st.session_state["risk_data"]["yield"] = {
                "predicted_yield": predicted,
                "crop": crop,
            }

        st.markdown("---")
        st.subheader("📈 Prediction Results")

        icon = "🌟" if predicted >= 5.0 else "👍" if predicted >= 3.5 else "🌱"
        col_a, col_b, col_c = st.columns([1, 2, 1])
        with col_b:
            st.markdown(f"""
            <div class="result-box" style="text-align: center;">
                <div style="font-size: 3rem;">{icon}</div>
                <h1 style="font-size: 3.5rem; margin: 8px 0; color: #4FC3F7;">{predicted}</h1>
                <div style="font-size: 1.2rem; color: #4FC3F7; font-weight: 600;">Tons / Acre</div>
                <div style="margin-top: 12px; color: #94A3B8;">
                    Expected yield for <strong style="color: #E2E8F0;">{crop}</strong> under given conditions
                </div>
            </div>
            """, unsafe_allow_html=True)

        quality = "Excellent" if predicted >= 5.5 else "Good" if predicted >= 3.5 else "Average" if predicted >= 2.0 else "Below Average"
        q_icon = "🌟" if quality == "Excellent" else "👍" if quality == "Good" else "📊" if quality == "Average" else "⚠️"

        st.markdown(f"""
        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 20px;">
            <div class="glass-card" style="text-align: center;">
                <div style="font-size: 2rem;">{q_icon}</div>
                <div style="color: #00C853; font-weight: 700;">{quality}</div>
                <div style="color: #94A3B8; font-size: 0.85rem;">Yield Quality</div>
            </div>
            <div class="glass-card" style="text-align: center;">
                <div style="font-size: 2rem;">🌱</div>
                <div style="color: #4FC3F7; font-weight: 700;">{crop}</div>
                <div style="color: #94A3B8; font-size: 0.85rem;">Crop Type</div>
            </div>
            <div class="glass-card" style="text-align: center;">
                <div style="font-size: 2rem;">📈</div>
                <div style="color: #FFD54F; font-weight: 700;">{predicted * 2.47:.2f}</div>
                <div style="color: #94A3B8; font-size: 0.85rem;">Tons / Hectare</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.subheader("📊 Comparison with Base Yield")
        diff = predicted - base_yield
        diff_pct = (diff / base_yield) * 100 if base_yield > 0 else 0
        diff_color = "#00C853" if diff >= 0 else "#FF5252"
        diff_icon = "📈" if diff >= 0 else "📉"

        st.markdown(f"""
        <div class="glass-card">
            <div style="display: flex; justify-content: space-around; text-align: center;">
                <div>
                    <div style="color: #94A3B8;">Base Yield</div>
                    <div style="font-size: 1.8rem; font-weight: 700; color: #94A3B8;">{base_yield}</div>
                    <div style="color: #64748B; font-size: 0.8rem;">tons/acre</div>
                </div>
                <div style="font-size: 2rem; display: flex; align-items: center;">→</div>
                <div>
                    <div style="color: #94A3B8;">Predicted Yield</div>
                    <div style="font-size: 1.8rem; font-weight: 700; color: #4FC3F7;">{predicted}</div>
                    <div style="color: #64748B; font-size: 0.8rem;">tons/acre</div>
                </div>
                <div style="font-size: 2rem; display: flex; align-items: center;">→</div>
                <div>
                    <div style="color: #94A3B8;">Difference</div>
                    <div style="font-size: 1.8rem; font-weight: 700; color: {diff_color};">{diff_icon} {diff:+.2f}</div>
                    <div style="color: #64748B; font-size: 0.8rem;">({diff_pct:+.1f}%)</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with st.expander("📖 About the Yield Prediction Model"):
        st.markdown(f"""
        <div class="glass-card">
            <h4>Model Details</h4>
            <p><strong>Algorithm:</strong> Random Forest Regressor</p>
            <p><strong>Features:</strong> {len(feature_names) if feature_names else 0} ({len(CROP_FEATURES)} numeric + crop dummies)</p>
            <p><strong>R² Score:</strong> {r2:.4f if r2 else 'N/A'}</p>
            <p><strong>MAE:</strong> {mae:.3f if mae else 'N/A'} tons/acre</p>
            <h4>How It Works</h4>
            <p>The model uses soil nutrients, environmental conditions, and crop type to predict
            expected yield in tons per acre. Higher R² indicates better prediction accuracy.</p>
        </div>
        """, unsafe_allow_html=True)
