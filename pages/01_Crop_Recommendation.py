import streamlit as st
import os, sys, joblib, pandas as pd
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from shared import apply_custom_css, page_header, recommendation_card, sidebar_footer

st.set_page_config(page_title="Crop Recommendation - AgriVerse AI", page_icon="🌾", layout="wide")
apply_custom_css()

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

page_header("🌾 Module 5: Crop Recommendation Engine", "AI-powered crop suggestions based on soil and environmental conditions", "🌾")

model_path = os.path.join(MODEL_DIR, "crop_recommendation.pkl")
model_loaded = False
model = None
features = None
accuracy = None

if os.path.exists(model_path):
    try:
        model_data = joblib.load(model_path)
        model = model_data["model"]
        features = model_data["features"]
        accuracy = model_data.get("accuracy", 0)
        model_loaded = True
    except Exception as e:
        st.error(f"Error loading model: {e}")

if not model_loaded:
    st.warning("⚠️ Crop recommendation model not found. Train it below to enable predictions.")
    if st.button("🚀 Train Crop Recommendation Model", use_container_width=True, type="primary"):
        with st.spinner("Training model..."):
            from src.module5_crop_recommendation import load_data, train_model, save_model
            df = load_data()
            model, accuracy = train_model(df)
            save_model(model, accuracy)
            st.cache_data.clear()
        st.success(f"Model trained with {accuracy:.2%} accuracy!")
        st.rerun()

if model_loaded and model is not None:
    with st.sidebar:
        st.markdown("<h3 style='color: #00C853;'>🌾 Input Parameters</h3>", unsafe_allow_html=True)
        st.markdown("Enter soil and environmental values:", unsafe_allow_html=True)
        n = st.number_input("Nitrogen (mg/kg)", 0, 200, 60)
        p = st.number_input("Phosphorus (mg/kg)", 0, 200, 45)
        k = st.number_input("Potassium (mg/kg)", 0, 200, 35)
        temp = st.number_input("Temperature (°C)", 0.0, 50.0, 25.0)
        humidity = st.number_input("Humidity (%)", 0, 100, 70)
        ph = st.number_input("Soil pH", 0.0, 14.0, 6.5)
        rainfall = st.number_input("Rainfall (mm)", 0, 400, 150)
        predict_btn = st.button("🌱 Recommend Crop", use_container_width=True)
    sidebar_footer()

    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader("📝 Input Summary")
        input_data = {
            "Nitrogen": n, "Phosphorus": p, "Potassium": k,
            "Temperature": temp, "Humidity": humidity,
            "pH": ph, "Rainfall": rainfall
        }
        st.dataframe(pd.DataFrame([input_data]), use_container_width=True, hide_index=True)
    with col2:
        st.metric("Model Accuracy", f"{accuracy:.1%}" if accuracy and accuracy < 1 else f"{accuracy:.2%}" if accuracy else "N/A")
        st.metric("Supported Crops", len(model.classes_))

    if predict_btn:
        with st.spinner("🌱 Analyzing soil and environmental conditions..."):
            input_values = {f: input_data.get(f, 0) for f in features}
            input_df = pd.DataFrame([input_values])
            probs = model.predict_proba(input_df)[0]
            top_indices = np.argsort(probs)[-3:][::-1]
            classes = model.classes_

        crop_results = []
        for i, idx in enumerate(top_indices):
            crop = classes[idx]
            confidence = round(probs[idx] * 100, 1)
            crop_results.append({"crop": crop, "confidence": confidence, "rank": i + 1})
        st.session_state["crop_results"] = crop_results

        st.markdown("---")
        st.subheader("🏆 Top Recommended Crops")

        rec_cols = st.columns(3)
        for res in crop_results:
            with rec_cols[res["rank"] - 1]:
                recommendation_card(res["crop"], res["confidence"], res["rank"])

        st.markdown("---")
        st.subheader("📊 Full Suitability Scores")
        all_scores = []
        for i, crop in enumerate(classes):
            all_scores.append({"Rank": i + 1, "Crop": crop, "Confidence Score": f"{probs[i]*100:.1f}%"})
        scores_df = pd.DataFrame(all_scores).sort_values("Confidence Score", ascending=False).reset_index(drop=True)
        scores_df.index = scores_df.index + 1
        st.dataframe(scores_df, use_container_width=True)

        top_crop = classes[top_indices[0]]
        top_conf = probs[top_indices[0]]
        st.markdown("---")
        st.subheader("💡 Smart Farming Advice")
        st.markdown(f"""
        <div class="glass-card">
            <p style="font-size: 1.1rem;">
                🌱 <strong>Top Recommendation:</strong> <span style="color: #00C853; font-weight: 700;">{top_crop}</span>
                with <strong>{top_conf*100:.1f}%</strong> confidence
            </p>
            <p style="color: #94A3B8; margin-top: 8px;">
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
            <p><strong>Features:</strong> {', '.join(features) if features else 'N/A'}</p>
            <p><strong>Crops Supported:</strong> {', '.join(sorted(model.classes_)) if model is not None else 'N/A'}</p>
            <p><strong>Accuracy:</strong> {accuracy:.2% if accuracy else 'N/A'}</p>
            <h4>How It Works</h4>
            <p>The model analyzes soil nutrients (N, P, K) and environmental factors (Temperature, Humidity, pH, Rainfall)
            to recommend the most suitable crop for cultivation. Higher confidence scores indicate better suitability.</p>
        </div>
        """, unsafe_allow_html=True)
