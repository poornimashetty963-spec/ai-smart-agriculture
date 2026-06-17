import os
import pandas as pd
import numpy as np

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def load_soil_data():
    path = os.path.join(DATA_DIR, "soil_data.csv")
    df = pd.read_csv(path)
    print(f"Loaded soil data: {df.shape[0]} rows, {df.shape[1]} columns")
    return df


def handle_missing_values(df):
    print("\n--- Step 1: Handle Missing Values ---")
    print(f"  Missing before:\n{df.isnull().sum()}")
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        df[col] = df[col].fillna(df[col].median())
    if 'SoilType' in df.columns:
        df['SoilType'] = df['SoilType'].fillna(df['SoilType'].mode()[0])
    print(f"  Missing after:\n{df.isnull().sum()}")
    print("  Result: All missing values handled.")
    return df


def normalize_soil_data(df):
    print("\n--- Step 2: Normalize Soil Data ---")
    nutrient_cols = ['Nitrogen', 'Phosphorus', 'Potassium', 'OrganicCarbon']
    df_norm = df.copy()
    for col in nutrient_cols:
        if col in df_norm.columns:
            min_v = df_norm[col].min()
            max_v = df_norm[col].max()
            df_norm[f'{col}_normalized'] = round(
                (df_norm[col] - min_v) / (max_v - min_v), 3
            )
    print(f"  Normalized columns added: {[c for c in df_norm.columns if 'normalized' in c]}")
    print(f"  Sample normalized data:\n{df_norm[[c for c in df_norm.columns if 'normalized' in c or c in nutrient_cols]].head()}")
    return df_norm


def nutrient_analysis(df):
    print("\n--- Step 3: Nutrient Analysis ---")
    N, P, K = df['Nitrogen'].mean(), df['Phosphorus'].mean(), df['Potassium'].mean()
    OC = df['OrganicCarbon'].mean()
    print(f"  Average Nutrient Levels:")
    print(f"    Nitrogen (N):      {N:.1f}")
    print(f"    Phosphorus (P):    {P:.1f}")
    print(f"    Potassium (K):     {K:.1f}")
    print(f"    Organic Carbon:    {OC:.2f}%")

    def nutrient_status(val, low, high):
        if val < low:
            return "Deficient"
        elif val > high:
            return "Excessive"
        return "Optimal"

    print(f"\n  Nutrient Status Assessment:")
    print(f"    Nitrogen:      {N:.1f} -> {nutrient_status(N, 40, 80)}")
    print(f"    Phosphorus:    {P:.1f} -> {nutrient_status(P, 30, 70)}")
    print(f"    Potassium:     {K:.1f} -> {nutrient_status(K, 25, 60)}")
    print(f"    Organic Carbon:{OC:.2f} -> {nutrient_status(OC, 0.5, 1.5)}")

    print(f"\n  pH Analysis:")
    avg_ph = df['pH'].mean()
    if avg_ph < 6.0:
        ph_desc = "Acidic"
    elif avg_ph < 6.5:
        ph_desc = "Slightly Acidic"
    elif avg_ph < 7.3:
        ph_desc = "Neutral"
    elif avg_ph < 8.0:
        ph_desc = "Slightly Alkaline"
    else:
        ph_desc = "Alkaline"
    print(f"    Average pH: {avg_ph:.1f} -> {ph_desc}")

    return {
        "avg_nitrogen": N, "avg_phosphorus": P, "avg_potassium": K,
        "avg_organic_carbon": OC, "avg_ph": avg_ph, "ph_category": ph_desc
    }


def categorize_soil(df):
    print("\n--- Step 4: Soil Categorization ---")

    def classify_texture(row):
        sand, silt, clay = row['Sand'], row['Silt'], row['Clay']
        if clay >= 35:
            return "Clay"
        elif silt >= 30 and clay >= 25:
            return "Clay Loam"
        elif sand >= 55:
            return "Sandy"
        elif sand >= 45 and clay <= 25:
            return "Sandy Loam"
        else:
            return "Loamy"

    df['TextureCategory'] = df.apply(classify_texture, axis=1)
    df['MatchWithSoilType'] = df['TextureCategory'] == df['SoilType']

    print(f"  Texture-based categories:\n{df['TextureCategory'].value_counts()}")
    print(f"\n  Match with original SoilType labels:")
    match_pct = df['MatchWithSoilType'].mean() * 100
    print(f"    Agreement: {match_pct:.1f}%")

    def fertility_score(row):
        score = 0
        if 60 <= row['Nitrogen'] <= 90:
            score += 25
        elif 40 <= row['Nitrogen'] < 60:
            score += 15
        if 40 <= row['Phosphorus'] <= 70:
            score += 25
        elif 25 <= row['Phosphorus'] < 40:
            score += 15
        if 35 <= row['Potassium'] <= 60:
            score += 25
        elif 20 <= row['Potassium'] < 35:
            score += 15
        if 0.8 <= row['OrganicCarbon'] <= 1.8:
            score += 25
        elif 0.4 <= row['OrganicCarbon'] < 0.8:
            score += 15
        return score

    df['FertilityScore'] = df.apply(fertility_score, axis=1)

    def fertility_label(score):
        if score >= 80:
            return "Very Fertile"
        elif score >= 60:
            return "Fertile"
        elif score >= 40:
            return "Moderately Fertile"
        elif score >= 20:
            return "Low Fertility"
        return "Poor"

    df['FertilityLabel'] = df['FertilityScore'].apply(fertility_label)
    print(f"\n  Fertility Distribution:\n{df['FertilityLabel'].value_counts()}")
    return df


def assess_soil_quality(df):
    print("\n--- Step 5: Soil Quality Assessment ---")

    def quality_score(row):
        score = 0
        if 6.0 <= row['pH'] <= 7.5:
            score += 20
        elif 5.5 <= row['pH'] < 6.0 or 7.5 < row['pH'] <= 8.0:
            score += 10
        if row['OrganicCarbon'] >= 1.0:
            score += 20
        elif row['OrganicCarbon'] >= 0.5:
            score += 10
        if 40 <= row['Nitrogen'] <= 90:
            score += 20
        if 30 <= row['Phosphorus'] <= 70:
            score += 20
        if 25 <= row['Potassium'] <= 60:
            score += 20
        return score

    df['QualityScore'] = df.apply(quality_score, axis=1).clip(0, 100)

    def quality_label(score):
        if score >= 80:
            return "Excellent"
        elif score >= 60:
            return "Good"
        elif score >= 40:
            return "Average"
        elif score >= 20:
            return "Poor"
        return "Very Poor"

    df['QualityLabel'] = df['QualityScore'].apply(quality_label)
    print(f"  Quality Distribution:\n{df['QualityLabel'].value_counts()}")
    print(f"\n  Average Quality Score: {df['QualityScore'].mean():.1f}/100")
    return df


def save_processed_data(df):
    path = os.path.join(DATA_DIR, "soil_processed.csv")
    df.to_csv(path, index=False)
    print(f"\n  Processed soil data saved: {path} ({df.shape[0]} rows, {df.shape[1]} columns)")


def main():
    print("=" * 60)
    print("  AI SMART AGRICULTURE - MODULE 4: SOIL DATA PROCESSING")
    print("=" * 60)

    df = load_soil_data()
    print(f"  Initial shape: {df.shape}")
    print(f"  Columns: {list(df.columns)}")

    df = handle_missing_values(df)
    df_norm = normalize_soil_data(df)
    nutrient_analysis(df)
    df_cat = categorize_soil(df)
    df_quality = assess_soil_quality(df_cat)
    df_quality['FertilityScore_normalized'] = round(
        (df_quality['FertilityScore'] - df_quality['FertilityScore'].min()) /
        (df_quality['FertilityScore'].max() - df_quality['FertilityScore'].min()), 3
    )
    save_processed_data(df_quality)

    print(f"\n{'='*55}")
    print("  MODULE 4 SUMMARY")
    print(f"{'='*55}")
    print("  Tasks Completed:")
    print("    1. Handled missing values (median/mode imputation)")
    print("    2. Normalized soil nutrient data (min-max scaling)")
    print("    3. Analyzed nutrient levels (N, P, K, OC, pH)")
    print("    4. Categorized soil by texture and fertility")
    print("    5. Assessed overall soil quality")
    print(f"\n  Final dataset: {df_quality.shape[0]} rows, {df_quality.shape[1]} columns")
    print("  Module 4 - Soil Data Processing: COMPLETE")


if __name__ == "__main__":
    main()
