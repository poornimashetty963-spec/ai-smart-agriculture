import streamlit as st
import os, sys, pandas as pd
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from shared import apply_custom_css, page_header, sidebar_footer

st.set_page_config(page_title="Datasets - AgriVerse AI", page_icon="📂", layout="wide")
apply_custom_css()

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

page_header("📂 Agriculture Datasets", "Explore the agricultural data powering our AI prediction models", "📂")

@st.cache_data
def load_all_datasets():
    datasets = {}
    for fname in ["crop_data.csv", "soil_data.csv", "soil_processed.csv", "weather_data.csv"]:
        path = os.path.join(DATA_DIR, fname)
        if os.path.exists(path):
            datasets[fname] = pd.read_csv(path)
    return datasets

def refresh_data():
    st.cache_data.clear()
    st.rerun()

main_tabs = st.tabs(["📊 Data Explorer", "⚙️ Module 3: Generate Data", "🔧 Module 4: Soil Processing"])

with main_tabs[0]:
    datasets = load_all_datasets()
    st.markdown("""
    <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 28px;">
    """, unsafe_allow_html=True)
    dcols = st.columns(4)
    dataset_info = [
        ("🌾", "Crop Data", "crop_data.csv", "Crop recommendations"),
        ("🧪", "Soil Data", "soil_data.csv", "Soil analysis"),
        ("✅", "Processed Soil", "soil_processed.csv", "Cleaned soil data"),
        ("🌤️", "Weather Data", "weather_data.csv", "Weather advisory"),
    ]
    for i, (emoji, label, fname, purpose) in enumerate(dataset_info):
        with dcols[i]:
            df = datasets.get(fname)
            if df is not None:
                st.markdown(f"""
                <div class="glass-card" style="text-align: center;">
                    <div style="font-size: 2rem;">{emoji}</div>
                    <div style="font-weight: 700; color: #E2E8F0;">{label}</div>
                    <div style="font-size: 1.3rem; font-weight: 700; color: #00C853;">{df.shape[0]:,}</div>
                    <div style="color: #94A3B8; font-size: 0.8rem;">{df.shape[1]} columns · {purpose}</div>
                </div>
                """, unsafe_allow_html=True)

    tabs = st.tabs(["🌾 Crop Data", "🧪 Soil Data", "✅ Processed Soil", "🌤️ Weather Data"])
    for tab, (fname, title, emoji) in zip(tabs, [
        ("crop_data.csv", "Crop Recommendation Dataset", "🌾"),
        ("soil_data.csv", "Soil Health Dataset", "🧪"),
        ("soil_processed.csv", "Processed Soil Dataset", "✅"),
        ("weather_data.csv", "Weather Dataset", "🌤️"),
    ]):
        with tab:
            df = datasets.get(fname)
            if df is not None:
                st.markdown(f"""
                <div class="glass-card" style="margin-bottom: 16px;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <h3 style="margin: 0;">{emoji} {title}</h3>
                            <p style="color: #94A3B8; margin: 4px 0 0 0;">
                                {df.shape[0]:,} rows · {df.shape[1]} columns ·
                                Memory: {df.memory_usage(deep=True).sum() / 1024:.1f} KB
                            </p>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.subheader("Data Preview")
                    st.dataframe(df.head(10), use_container_width=True, height=320)
                with col2:
                    st.subheader("Column Info")
                    dtype_data = []
                    for col in df.columns:
                        dtype_data.append({
                            "Column": col,
                            "Type": str(df[col].dtype),
                            "Non-Null": df[col].count(),
                            "Unique": df[col].nunique() if df[col].dtype == 'object' else '-',
                        })
                    st.dataframe(pd.DataFrame(dtype_data), use_container_width=True, hide_index=True)
                    st.subheader("Quick Stats")
                    num_cols = df.select_dtypes(include=[np.number]).columns
                    if len(num_cols) > 0:
                        st.dataframe(df[num_cols].describe().round(2), use_container_width=True)
                with st.expander("Missing Value Analysis"):
                    missing = df.isnull().sum()
                    missing_pct = (missing / len(df)) * 100
                    missing_df = pd.DataFrame({"Column": missing.index, "Missing Count": missing.values, "Missing %": [f"{p:.1f}%" for p in missing_pct.values]})
                    missing_df = missing_df[missing_df["Missing Count"] > 0]
                    if len(missing_df) > 0:
                        st.dataframe(missing_df, use_container_width=True, hide_index=True)
                    else:
                        st.success("No missing values found in this dataset!")
                if df.select_dtypes(include=[np.number]).shape[1] >= 2:
                    with st.expander("Correlation Heatmap"):
                        num_df = df.select_dtypes(include=[np.number])
                        if num_df.shape[1] >= 2 and num_df.shape[0] > 1:
                            corr = num_df.corr()
                            st.dataframe(corr.round(2).style.background_gradient(cmap='RdYlGn', vmin=-1, vmax=1), use_container_width=True)
            else:
                st.warning(f"Dataset `{fname}` not found. Go to 'Module 3' tab to generate it.")

    st.markdown("---")
    st.subheader("Overall Dataset Statistics")
    total_records = sum(df.shape[0] for df in datasets.values())
    total_cols = sum(df.shape[1] for df in datasets.values())
    st.markdown(f"""
    <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;">
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 2rem;">📚</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #00C853;">{len(datasets)}</div>
            <div style="color: #94A3B8;">Datasets Loaded</div>
        </div>
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 2rem;">📊</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #4FC3F7;">{total_records:,}</div>
            <div style="color: #94A3B8;">Total Records</div>
        </div>
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 2rem;">📋</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #FFD54F;">{total_cols}</div>
            <div style="color: #94A3B8;">Total Columns</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with main_tabs[1]:
    st.markdown("""
    <div class="glass-card" style="margin-bottom: 20px;">
        <div style="display: flex; align-items: center; gap: 16px;">
            <span style="font-size: 2.5rem;">⚙️</span>
            <div>
                <h2 style="margin: 0;">Module 3: Agriculture Dataset Collection</h2>
                <p style="color: #94A3B8; margin: 4px 0 0 0;">
                    Generate synthetic agricultural datasets for crop recommendation, soil analysis, and weather advisory
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    gen_col1, gen_col2 = st.columns([1, 1])
    with gen_col1:
        st.markdown("#### Dataset Sources")
        st.markdown("""
        <div class="glass-card">
            <ul style="color: #94A3B8; line-height: 2;">
                <li><strong style="color: #E2E8F0;">Crop Dataset</strong> — 11 crops × 7 features (N, P, K, Temp, Humidity, pH, Rainfall)</li>
                <li><strong style="color: #E2E8F0;">Soil Dataset</strong> — 5 soil types × 9 features (nutrients, texture, pH, organic carbon)</li>
                <li><strong style="color: #E2E8F0;">Weather Dataset</strong> — 4 seasons × 7 features (temp, humidity, rainfall, wind, condition)</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    with gen_col2:
        st.markdown("#### Dataset Fields")
        st.markdown("""
        <div class="glass-card">
            <table style="width: 100%; font-size: 0.85rem;">
                <tr><th style="color: #00C853;">Column</th><th style="color: #00C853;">Meaning</th></tr>
                <tr><td>Nitrogen</td><td>Soil nutrient (mg/kg)</td></tr>
                <tr><td>Phosphorus</td><td>Soil nutrient (mg/kg)</td></tr>
                <tr><td>Potassium</td><td>Soil nutrient (mg/kg)</td></tr>
                <tr><td>Temperature</td><td>Environmental condition (°C)</td></tr>
                <tr><td>Humidity</td><td>Environmental condition (%)</td></tr>
                <tr><td>Rainfall</td><td>Rainfall amount (mm)</td></tr>
                <tr><td>Crop</td><td>Recommended crop label</td></tr>
            </table>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    from src.data_collection import generate_crop_dataset, generate_soil_dataset, generate_weather_dataset, save_dataset

    gen_tabs = st.tabs(["🌾 Generate All Datasets", "📋 Preview Generated Data"])

    with gen_tabs[0]:
        st.markdown("#### Generate Datasets")
        st.markdown("Click to generate 500 synthetic records for each dataset. This will overwrite existing data.")

        col_n = st.columns([1, 1, 1])
        with col_n[0]:
            n_records = st.number_input("Number of records per dataset", 100, 2000, 500, step=100)

        if st.button("⚡ Generate All Datasets", use_container_width=True, type="primary"):
            with st.status("Generating agricultural datasets...", expanded=True) as status:
                st.write("🌾 Generating crop recommendation dataset...")
                crop_df = generate_crop_dataset(n_records)
                save_dataset(crop_df, "crop_data.csv")
                st.write(f"  → {crop_df.shape[0]} rows, {crop_df.shape[1]} columns")

                st.write("🧪 Generating soil health dataset...")
                soil_df = generate_soil_dataset(n_records)
                save_dataset(soil_df, "soil_data.csv")
                st.write(f"  → {soil_df.shape[0]} rows, {soil_df.shape[1]} columns")

                st.write("🌤️ Generating weather dataset...")
                weather_df = generate_weather_dataset(n_records)
                save_dataset(weather_df, "weather_data.csv")
                st.write(f"  → {weather_df.shape[0]} rows, {weather_df.shape[1]} columns")

                status.update(label="✅ All datasets generated successfully!", state="complete")

            st.success("Datasets saved! Refresh the 'Data Explorer' tab to see new data.")
            if st.button("🔄 Refresh Data"):
                refresh_data()

    with gen_tabs[1]:
        st.markdown("#### Sample Data Preview")
        sample_crop = generate_crop_dataset(5)
        sample_soil = generate_soil_dataset(5)
        sample_weather = generate_weather_dataset(5)
        st.markdown("**🌾 Crop Data Sample:**")
        st.dataframe(sample_crop, use_container_width=True, hide_index=True)
        st.markdown("**🧪 Soil Data Sample:**")
        st.dataframe(sample_soil, use_container_width=True, hide_index=True)
        st.markdown("**🌤️ Weather Data Sample:**")
        st.dataframe(sample_weather, use_container_width=True, hide_index=True)

with main_tabs[2]:
    st.markdown("""
    <div class="glass-card" style="margin-bottom: 20px;">
        <div style="display: flex; align-items: center; gap: 16px;">
            <span style="font-size: 2.5rem;">🔧</span>
            <div>
                <h2 style="margin: 0;">Module 4: Soil Data Processing</h2>
                <p style="color: #94A3B8; margin: 4px 0 0 0;">
                    Clean, normalize, and analyze soil data for quality assessment and fertility scoring
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    from src.soil_processing import (
        load_soil_data, handle_missing_values, normalize_soil_data,
        nutrient_analysis, categorize_soil, assess_soil_quality
    )

    raw_soil = None
    raw_path = os.path.join(DATA_DIR, "soil_data.csv")
    if os.path.exists(raw_path):
        raw_soil = pd.read_csv(raw_path)

    if raw_soil is None:
        st.warning("No raw soil data found. Go to 'Module 3' tab to generate data first.")
    else:
        st.markdown(f"<p style='color: #94A3B8;'>Raw soil data loaded: <strong>{raw_soil.shape[0]}</strong> rows, <strong>{raw_soil.shape[1]}</strong> columns</p>", unsafe_allow_html=True)

        st.markdown("#### Processing Pipeline")
        st.markdown("""
        <div style="display: flex; gap: 8px; margin: 16px 0; flex-wrap: wrap;">
            <div class="glass-card" style="padding: 8px 16px; text-align: center; flex: 1; min-width: 120px;">
                <div style="font-size: 1.5rem;">1️⃣</div>
                <div style="font-size: 0.8rem; color: #94A3B8;">Handle Missing</div>
            </div>
            <div class="glass-card" style="padding: 8px 16px; text-align: center; flex: 1; min-width: 120px;">
                <div style="font-size: 1.5rem;">2️⃣</div>
                <div style="font-size: 0.8rem; color: #94A3B8;">Normalize</div>
            </div>
            <div class="glass-card" style="padding: 8px 16px; text-align: center; flex: 1; min-width: 120px;">
                <div style="font-size: 1.5rem;">3️⃣</div>
                <div style="font-size: 0.8rem; color: #94A3B8;">Nutrient Analysis</div>
            </div>
            <div class="glass-card" style="padding: 8px 16px; text-align: center; flex: 1; min-width: 120px;">
                <div style="font-size: 1.5rem;">4️⃣</div>
                <div style="font-size: 0.8rem; color: #94A3B8;">Categorize</div>
            </div>
            <div class="glass-card" style="padding: 8px 16px; text-align: center; flex: 1; min-width: 120px;">
                <div style="font-size: 1.5rem;">5️⃣</div>
                <div style="font-size: 0.8rem; color: #94A3B8;">Quality Score</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("🔧 Run Full Soil Processing Pipeline", use_container_width=True, type="primary"):
            with st.status("Running soil processing pipeline...", expanded=True) as status:
                st.write("**Step 1:** Handling missing values...")
                df_clean = handle_missing_values(raw_soil.copy())
                st.write(f"  Shape: {df_clean.shape}")
                st.dataframe(df_clean.isnull().sum().to_frame("Missing").T, use_container_width=True)

                st.write("**Step 2:** Normalizing soil data...")
                df_norm = normalize_soil_data(df_clean)
                norm_cols = [c for c in df_norm.columns if 'normalized' in c]
                st.write(f"  Added columns: {norm_cols}")
                st.dataframe(df_norm[norm_cols].head(), use_container_width=True)

                st.write("**Step 3:** Analyzing nutrient levels...")
                nutrients = nutrient_analysis(df_clean)
                nut_df = pd.DataFrame([nutrients])
                st.dataframe(nut_df, use_container_width=True, hide_index=True)

                st.write("**Step 4:** Categorizing soil...")
                df_cat = categorize_soil(df_norm)
                st.write(f"  Texture categories: {df_cat['TextureCategory'].value_counts().to_dict()}")

                st.write("**Step 5:** Assessing soil quality...")
                df_quality = assess_soil_quality(df_cat)
                st.write(f"  Average quality: {df_quality['QualityScore'].mean():.1f}/100")
                st.write(f"  Quality distribution: {df_quality['QualityLabel'].value_counts().to_dict()}")

                processed_path = os.path.join(DATA_DIR, "soil_processed.csv")
                df_quality.to_csv(processed_path, index=False)
                st.write(f"  Saved: soil_processed.csv ({df_quality.shape[0]} rows)")

                status.update(label="Soil processing complete!", state="complete")

            st.success("Soil data processed and saved!")
            proc_df = pd.read_csv(processed_path) if os.path.exists(processed_path) else df_quality
            st.subheader("Processed Data Preview")
            st.dataframe(proc_df.head(10), use_container_width=True)

            st.subheader("Processing Summary")
            qual_dist = proc_df['QualityLabel'].value_counts() if 'QualityLabel' in proc_df.columns else {}
            fert_dist = proc_df['FertilityLabel'].value_counts() if 'FertilityLabel' in proc_df.columns else {}
            sum_cols = st.columns(2)
            with sum_cols[0]:
                st.markdown("**Quality Distribution:**")
                if len(qual_dist) > 0:
                    for k, v in qual_dist.items():
                        st.markdown(f"- {k}: {v}")
            with sum_cols[1]:
                st.markdown("**Fertility Distribution:**")
                if len(fert_dist) > 0:
                    for k, v in fert_dist.items():
                        st.markdown(f"- {k}: {v}")

            if st.button("🔄 Refresh Data"):
                refresh_data()

        st.subheader("Raw Data Preview")
        st.dataframe(raw_soil.head(10), use_container_width=True)
