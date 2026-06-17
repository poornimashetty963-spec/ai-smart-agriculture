import os
import joblib
import pandas as pd
import numpy as np

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

CROP_FEATURES = ['Nitrogen', 'Phosphorus', 'Potassium', 'Temperature', 'Humidity', 'pH', 'Rainfall']

CROP_BASE_YIELD = {
    "Rice": 5.0, "Wheat": 4.2, "Maize": 3.8, "Sugarcane": 6.5, "Cotton": 3.0,
    "Gram": 2.2, "Barley": 2.8, "Groundnut": 3.5, "Soybean": 3.2, "Turmeric": 4.0, "Mustard": 2.5
}


class YieldPredictor:
    def __init__(self):
        self.model = None
        self.feature_names = None
        self.r2 = None
        self.mae = None
        self.loaded = False
        self._load_model()

    def _load_model(self):
        path = os.path.join(MODEL_DIR, "yield_prediction.pkl")
        if not os.path.exists(path):
            return
        try:
            data = joblib.load(path)
            self.model = data["model"]
            self.feature_names = data.get("feature_names", [])
            self.r2 = data.get("r2", 0)
            self.mae = data.get("mae", 0)
            self.loaded = True
        except Exception as e:
            raise RuntimeError(f"Failed to load yield model: {e}")

    def predict(self, crop, n, p, k, temp, humidity, ph, rainfall):
        if not self.loaded or self.model is None:
            base = CROP_BASE_YIELD.get(crop, 3.0)
            n_effect = (n - 50) / 50 * 0.3
            p_effect = (p - 40) / 40 * 0.2
            k_effect = (k - 35) / 35 * 0.15
            t_effect = -abs(temp - 26) / 26 * 0.2
            h_effect = -abs(humidity - 70) / 70 * 0.15
            ph_effect = -abs(ph - 6.5) / 6.5 * 0.15
            r_effect = max(-0.3, min(0.3, (rainfall - 150) / 150 * 0.2))
            predicted = base * (1 + n_effect + p_effect + k_effect + t_effect + h_effect + ph_effect + r_effect)
            return round(max(0.5, predicted), 2), False

        row_dict = {
            'Nitrogen': n, 'Phosphorus': p, 'Potassium': k,
            'Temperature': temp, 'Humidity': humidity,
            'pH': ph, 'Rainfall': rainfall
        }

        known_crops = sorted(CROP_BASE_YIELD.keys())
        for c in known_crops[1:]:
            row_dict[f'Crop_{c}'] = 1 if c == crop else 0

        input_df = pd.DataFrame([row_dict])
        input_df = input_df.reindex(columns=self.feature_names, fill_value=0)
        prediction = self.model.predict(input_df)[0]
        return round(prediction, 2), True

    def get_base_yield(self, crop):
        return CROP_BASE_YIELD.get(crop, 3.0)

    def get_crops(self):
        return list(CROP_BASE_YIELD.keys())

    def get_metrics(self):
        return self.r2, self.mae
