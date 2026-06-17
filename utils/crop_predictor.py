import os
import joblib
import pandas as pd
import numpy as np

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

FEATURES = ['Nitrogen', 'Phosphorus', 'Potassium', 'Temperature', 'Humidity', 'pH', 'Rainfall']


class CropPredictor:
    def __init__(self):
        self.model = None
        self.features = None
        self.accuracy = None
        self.loaded = False
        self._load_model()

    def _load_model(self):
        path = os.path.join(MODEL_DIR, "crop_recommendation.pkl")
        if not os.path.exists(path):
            return
        try:
            data = joblib.load(path)
            self.model = data["model"]
            self.features = data.get("features", FEATURES)
            self.accuracy = data.get("accuracy", 0)
            self.loaded = True
        except Exception as e:
            raise RuntimeError(f"Failed to load crop model: {e}")

    def predict(self, n, p, k, temp, humidity, ph, rainfall):
        if not self.loaded or self.model is None:
            raise RuntimeError("Crop model not loaded")

        input_dict = {
            'Nitrogen': n, 'Phosphorus': p, 'Potassium': k,
            'Temperature': temp, 'Humidity': humidity,
            'pH': ph, 'Rainfall': rainfall
        }
        input_values = {f: input_dict.get(f, 0) for f in self.features}
        input_df = pd.DataFrame([input_values])
        probs = self.model.predict_proba(input_df)[0]
        top_indices = np.argsort(probs)[-3:][::-1]
        classes = self.model.classes_

        results = []
        for i, idx in enumerate(top_indices):
            results.append({
                "rank": i + 1,
                "crop": classes[idx],
                "confidence": round(probs[idx] * 100, 1)
            })

        all_scores = []
        for i, crop in enumerate(classes):
            all_scores.append({
                "Crop": crop,
                "Confidence": f"{probs[i]*100:.1f}%"
            })
        all_scores.sort(key=lambda x: float(x["Confidence"].rstrip('%')), reverse=True)

        return results, all_scores

    def get_classes(self):
        if self.model is not None:
            return list(self.model.classes_)
        return []

    def get_accuracy(self):
        return self.accuracy
