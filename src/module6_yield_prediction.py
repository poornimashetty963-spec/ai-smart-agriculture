import os
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

CROP_FEATURES = ['Nitrogen', 'Phosphorus', 'Potassium', 'Temperature', 'Humidity', 'pH', 'Rainfall']

CROP_BASE_YIELD = {
    "Rice": 5.0, "Wheat": 4.2, "Maize": 3.8, "Sugarcane": 6.5,
    "Cotton": 3.0, "Gram": 2.2, "Barley": 2.8, "Groundnut": 3.5,
    "Soybean": 3.2, "Turmeric": 4.0, "Mustard": 2.5
}


def load_data():
    crop_path = os.path.join(DATA_DIR, "crop_data.csv")
    soil_path = os.path.join(DATA_DIR, "soil_processed.csv")

    crop_df = pd.read_csv(crop_path)
    print(f"Loaded crop data: {crop_df.shape[0]} rows")

    soil_df = None
    if os.path.exists(soil_path):
        soil_df = pd.read_csv(soil_path)
        print(f"Loaded soil data: {soil_df.shape[0]} rows")

    return crop_df, soil_df


def generate_yield_target(df):
    print("\n--- Generating Synthetic Yield Target ---")
    np.random.seed(42)
    yields = []
    for _, row in df.iterrows():
        crop = row['Crop']
        base = CROP_BASE_YIELD.get(crop, 3.0)

        n_effect = (row['Nitrogen'] - 50) / 50 * 0.3
        p_effect = (row['Phosphorus'] - 40) / 40 * 0.2
        k_effect = (row['Potassium'] - 35) / 35 * 0.15
        t_effect = -abs(row['Temperature'] - 26) / 26 * 0.2
        h_effect = -abs(row['Humidity'] - 70) / 70 * 0.15
        ph_effect = -abs(row['pH'] - 6.5) / 6.5 * 0.15
        r_effect = min(0.3, max(-0.3, (row['Rainfall'] - 150) / 150 * 0.2))

        noise = np.random.normal(0, 0.15)
        y = base * (1 + n_effect + p_effect + k_effect + t_effect + h_effect + ph_effect + r_effect + noise)
        yields.append(round(max(0.5, y), 2))

    df['Yield_Tons_Per_Acre'] = yields
    print(f"  Generated yield data: {df['Yield_Tons_Per_Acre'].mean():.2f} tons/acre avg")
    print(f"  Range: {df['Yield_Tons_Per_Acre'].min():.2f} - {df['Yield_Tons_Per_Acre'].max():.2f}")
    print(f"  By crop:\n{df.groupby('Crop')['Yield_Tons_Per_Acre'].mean().round(2).to_string()}")
    return df


def prepare_features(df):
    print("\n--- Preparing Features ---")
    X = pd.get_dummies(df[CROP_FEATURES + ['Crop']], columns=['Crop'], drop_first=True)
    y = df['Yield_Tons_Per_Acre']
    feature_names = list(X.columns)
    print(f"  Features: {len(feature_names)} ({len(CROP_FEATURES)} numeric + {len(feature_names) - len(CROP_FEATURES)} crop dummies)")
    print(f"  Samples: {X.shape[0]}")
    return X, y, feature_names


def train_model(X, y):
    print("\n--- Training Yield Prediction Model ---")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"  Training samples: {X_train.shape[0]}")
    print(f"  Testing samples:  {X_test.shape[0]}")

    model = RandomForestRegressor(n_estimators=200, max_depth=15, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))

    print(f"\n  R² Score:  {r2:.4f}")
    print(f"  MAE:       {mae:.4f} tons/acre")
    print(f"  RMSE:      {rmse:.4f} tons/acre")
    print(f"  Accuracy (within 20%): {np.mean(np.abs(y_pred - y_test) / y_test <= 0.20):.1%}")

    return model, r2, mae, rmse


def predict_yield(model, feature_names, crop, nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall):
    base = {
        'Nitrogen': nitrogen, 'Phosphorus': phosphorus, 'Potassium': potassium,
        'Temperature': temperature, 'Humidity': humidity, 'pH': ph, 'Rainfall': rainfall
    }
    row = {}
    for f in CROP_FEATURES:
        row[f] = base[f]
    known_crops = sorted(set(CROP_BASE_YIELD.keys()))
    for c in known_crops[1:]:
        row[f'Crop_{c}'] = 1 if c == crop else 0
    input_df = pd.DataFrame([row])
    input_df = input_df.reindex(columns=feature_names, fill_value=0)
    pred = model.predict(input_df)[0]
    return round(pred, 2)


def predict_examples(model, feature_names):
    print("\n--- Example Yield Predictions ---")
    examples = [
        {"crop": "Rice", "N": 85, "P": 55, "K": 45, "T": 26.5, "H": 82, "pH": 6.7, "R": 220},
        {"crop": "Wheat", "N": 45, "P": 38, "K": 30, "T": 18.5, "H": 62, "pH": 7.2, "R": 80},
        {"crop": "Maize", "N": 60, "P": 50, "K": 40, "T": 23.5, "H": 75, "pH": 6.5, "R": 120},
        {"crop": "Sugarcane", "N": 80, "P": 70, "K": 60, "T": 32.0, "H": 85, "pH": 6.3, "R": 280},
        {"crop": "Cotton", "N": 55, "P": 40, "K": 35, "T": 28.0, "H": 60, "pH": 7.5, "R": 100},
        {"crop": "Barley", "N": 30, "P": 22, "K": 18, "T": 15.0, "H": 40, "pH": 7.8, "R": 35},
    ]
    for ex in examples:
        y = predict_yield(
            model, feature_names,
            ex["crop"], ex["N"], ex["P"], ex["K"],
            ex["T"], ex["H"], ex["pH"], ex["R"]
        )
        print(f"  {ex['crop']:10s} -> {y:.1f} tons/acre  "
              f"(N={ex['N']}, P={ex['P']}, K={ex['K']}, "
              f"T={ex['T']}C, H={ex['H']}%, pH={ex['pH']}, R={ex['R']}mm)")


def show_comparison_table(model, X, y, feature_names):
    print("\n--- Predicted Yield Results ---")
    y_pred = model.predict(X)
    crop_cols = [c for c in X.columns if c.startswith('Crop_')]
    crop_labels = X[crop_cols].idxmax(axis=1).str.replace('Crop_', '')
    results = pd.DataFrame({"Crop": crop_labels, "Actual": y.values, "Predicted": y_pred})
    summary = results.groupby('Crop').agg({'Actual': 'mean', 'Predicted': 'mean'}).round(2)
    summary.columns = ['Yield (Tons/Acre)', 'Predicted (Tons/Acre)']
    print(f"\n{summary.to_string()}")


def save_model(model, feature_names, r2, mae, rmse):
    os.makedirs(MODEL_DIR, exist_ok=True)
    path = os.path.join(MODEL_DIR, "yield_prediction.pkl")
    joblib.dump({
        "model": model,
        "feature_names": feature_names,
        "crop_features": CROP_FEATURES,
        "crops": list(CROP_BASE_YIELD.keys()),
        "r2": r2,
        "mae": mae,
        "rmse": rmse
    }, path)
    print(f"\n  Model saved: {path}")


def main():
    print("=" * 60)
    print("  AI SMART AGRICULTURE - MODULE 6: YIELD PREDICTION SYSTEM")
    print("=" * 60)

    crop_df, soil_df = load_data()

    df = generate_yield_target(crop_df)

    X, y, feature_names = prepare_features(df)

    model, r2, mae, rmse = train_model(X, y)

    predict_examples(model, feature_names)

    show_comparison_table(model, X, y, feature_names)

    save_model(model, feature_names, r2, mae, rmse)

    print(f"\n{'='*55}")
    print("  MODULE 6 SUMMARY")
    print(f"{'='*55}")
    print(f"  Model: Random Forest Regressor")
    print(f"  Features: {len(feature_names)} ({len(CROP_FEATURES)} numeric + crop dummies)")
    print(f"  R² Score:  {r2:.4f}")
    print(f"  MAE:       {mae:.4f} tons/acre")
    print(f"  RMSE:      {rmse:.4f} tons/acre")
    print(f"  Model saved: models/yield_prediction.pkl")
    print("  Module 6 - Yield Prediction System: COMPLETE")


def predict_interactive():
    model_path = os.path.join(MODEL_DIR, "yield_prediction.pkl")
    if not os.path.exists(model_path):
        print("Model not found. Run training first (python -m src.module6_yield_prediction)")
        return
    data = joblib.load(model_path)
    model = data["model"]
    feature_names = data["feature_names"]
    crops = data["crops"]
    print("Yield Prediction Engine Ready.")
    print("Select crop and enter field conditions:")
    print(f"  Available crops: {', '.join(crops)}")
    try:
        crop = input("  Crop: ").strip().title()
        if crop not in CROP_BASE_YIELD:
            print(f"Unknown crop '{crop}'")
            return
        vals = {}
        for f in CROP_FEATURES:
            vals[f] = float(input(f"  {f}: "))
        y = predict_yield(
            model, feature_names, crop,
            vals['Nitrogen'], vals['Phosphorus'], vals['Potassium'],
            vals['Temperature'], vals['Humidity'], vals['pH'], vals['Rainfall']
        )
        print(f"\n  Crop: {crop}")
        print(f"  Expected Yield: {y} Tons/Acre")
    except Exception as e:
        print(f"Invalid input: {e}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "predict":
        predict_interactive()
    else:
        main()
