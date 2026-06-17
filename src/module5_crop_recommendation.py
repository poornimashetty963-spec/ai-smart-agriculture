import os
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

FEATURES = ['Nitrogen', 'Phosphorus', 'Potassium', 'Temperature', 'Humidity', 'pH', 'Rainfall']


def load_data():
    path = os.path.join(DATA_DIR, "crop_data.csv")
    df = pd.read_csv(path)
    print(f"Loaded crop data: {df.shape[0]} rows, {df.shape[1]} columns")
    print(f"  Crops: {df['Crop'].nunique()} varieties")
    print(f"  Crop distribution:\n{df['Crop'].value_counts()}")
    return df


def train_model(df):
    print("\n--- Training Crop Recommendation Model ---")
    X = df[FEATURES]
    y = df['Crop']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"  Training samples: {X_train.shape[0]}")
    print(f"  Testing samples:  {X_test.shape[0]}")

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\n  Test Accuracy: {accuracy:.2%}")

    print(f"\n  Classification Report:")
    print(classification_report(y_test, y_pred))

    feature_importance = pd.DataFrame({
        'Feature': FEATURES,
        'Importance': model.feature_importances_
    }).sort_values('Importance', ascending=False)
    print(f"\n  Feature Importance:\n{feature_importance}")

    return model, accuracy


def predict_crop(model, features):
    feature_values = {f: features.get(f, 0) for f in FEATURES}
    input_df = pd.DataFrame([feature_values])
    probs = model.predict_proba(input_df)[0]
    top_idx = np.argsort(probs)[-3:][::-1]
    classes = model.classes_
    results = []
    for idx in top_idx:
        results.append({
            "crop": classes[idx],
            "confidence": round(probs[idx] * 100, 1)
        })
    return results


def predict_example(model):
    print("\n--- Example Predictions ---")
    examples = [
        {"Nitrogen": 85, "Phosphorus": 55, "Potassium": 45,
         "Temperature": 26.5, "Humidity": 82, "pH": 6.7, "Rainfall": 220},
        {"Nitrogen": 45, "Phosphorus": 38, "Potassium": 30,
         "Temperature": 18.5, "Humidity": 62, "pH": 7.2, "Rainfall": 80},
        {"Nitrogen": 60, "Phosphorus": 50, "Potassium": 40,
         "Temperature": 23.5, "Humidity": 75, "pH": 6.5, "Rainfall": 120},
        {"Nitrogen": 80, "Phosphorus": 70, "Potassium": 60,
         "Temperature": 32.0, "Humidity": 85, "pH": 6.3, "Rainfall": 280},
        {"Nitrogen": 55, "Phosphorus": 40, "Potassium": 35,
         "Temperature": 28.0, "Humidity": 60, "pH": 7.5, "Rainfall": 100},
    ]
    for i, ex in enumerate(examples, 1):
        results = predict_crop(model, ex)
        print(f"\n  Example {i}:")
        print(f"    N={ex['Nitrogen']}, P={ex['Phosphorus']}, K={ex['Potassium']}, "
              f"T={ex['Temperature']}C, H={ex['Humidity']}%, pH={ex['pH']}, R={ex['Rainfall']}mm")
        for r in results:
            print(f"    -> {r['crop']:12s} Confidence: {r['confidence']}%")


def save_model(model, accuracy):
    os.makedirs(MODEL_DIR, exist_ok=True)
    path = os.path.join(MODEL_DIR, "crop_recommendation.pkl")
    joblib.dump({"model": model, "features": FEATURES, "accuracy": accuracy}, path)
    print(f"\n  Model saved: {path}")


def main():
    print("=" * 60)
    print("  AI SMART AGRICULTURE - MODULE 5: CROP RECOMMENDATION ENGINE")
    print("=" * 60)

    df = load_data()
    model, accuracy = train_model(df)
    predict_example(model)
    save_model(model, accuracy)

    print(f"\n{'='*55}")
    print("  MODULE 5 SUMMARY")
    print(f"{'='*55}")
    print(f"  Model: Random Forest Classifier")
    print(f"  Features: {', '.join(FEATURES)}")
    print(f"  Crops supported: {df['Crop'].nunique()}")
    print(f"  Test Accuracy: {accuracy:.2%}")
    print(f"  Model saved: models/crop_recommendation.pkl")
    print("  Module 5 - Crop Recommendation Engine: COMPLETE")


def recommend():
    model_path = os.path.join(MODEL_DIR, "crop_recommendation.pkl")
    if not os.path.exists(model_path):
        print("Model not found. Run training first.")
        return
    data = joblib.load(model_path)
    model = data["model"]
    print("Crop Recommendation Engine Ready.")
    print("Enter soil and environmental values:")
    try:
        vals = {}
        for f in FEATURES:
            vals[f] = float(input(f"  {f}: "))
        results = predict_crop(model, vals)
        print(f"\n  Top Recommendations:")
        for r in results:
            print(f"    {r['crop']:12s} Confidence: {r['confidence']}%")
    except:
        print("Invalid input.")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "recommend":
        recommend()
    else:
        main()
