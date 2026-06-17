import os
import json
import pandas as pd
from io import BytesIO

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

DISEASE_CONDITIONS = {
    "Leaf Blight": {
        "temp_range": (22, 30),
        "humidity_min": 80,
        "rainfall_min": 80,
        "description": "Fungal disease causing brown spots and wilting of leaves",
        "symptoms": ["Brown spots on leaves", "Yellowing leaf margins", "Wilting foliage", "Premature leaf drop"],
        "treatment": ["Apply copper-based fungicides", "Remove infected plant debris", "Ensure proper air circulation", "Avoid overhead irrigation"],
        "prevention": ["Use disease-resistant varieties", "Practice crop rotation", "Maintain proper plant spacing", "Apply neem oil spray weekly"],
        "crops_affected": ["Rice", "Maize", "Wheat", "Sugarcane"],
    },
    "Rust Disease": {
        "temp_range": (18, 28),
        "humidity_min": 75,
        "rainfall_min": 60,
        "description": "Fungal disease characterized by reddish-brown pustules on leaves",
        "symptoms": ["Reddish-brown pustules on leaves", "Orange powdery spores", "Stunted plant growth", "Leaf curling and distortion"],
        "treatment": ["Apply sulfur-based fungicides", "Use systemic fungicides like triadimefon", "Remove severely infected plants", "Clean tools after handling infected plants"],
        "prevention": ["Plant rust-resistant varieties", "Avoid dense planting", "Apply fungicide at first sign", "Monitor fields regularly during humid weather"],
        "crops_affected": ["Wheat", "Maize", "Sugarcane", "Barley", "Gram"],
    },
    "Powdery Mildew": {
        "temp_range": (15, 25),
        "humidity_min": 60,
        "rainfall_min": 30,
        "description": "Fungal disease with white powdery growth on leaf surfaces",
        "symptoms": ["White powdery coating on leaves", "Distorted new growth", "Yellowing and dropping leaves", "Reduced fruit quality"],
        "treatment": ["Apply potassium bicarbonate solution", "Use sulfur-based fungicides", "Apply neem oil spray", "Improve air circulation around plants"],
        "prevention": ["Choose resistant cultivars", "Avoid excessive nitrogen fertilizer", "Water at soil level not foliage", "Prune dense growth for airflow"],
        "crops_affected": ["Wheat", "Barley", "Gram", "Mustard", "Groundnut"],
    },
    "Bacterial Spot": {
        "temp_range": (25, 35),
        "humidity_min": 75,
        "rainfall_min": 100,
        "description": "Bacterial infection causing water-soaked spots on leaves and fruits",
        "symptoms": ["Water-soaked dark spots on leaves", "Yellow halos around spots", "Fruit lesions and scarring", "Leaf dropping and defoliation"],
        "treatment": ["Apply copper-based bactericides", "Remove and destroy infected plants", "Avoid working in wet fields", "Apply streptomycin-based sprays"],
        "prevention": ["Use certified disease-free seeds", "Practice 2-3 year crop rotation", "Avoid overhead irrigation", "Apply copper spray preventively"],
        "crops_affected": ["Cotton", "Tomato", "Sugarcane", "Groundnut", "Soybean"],
    },
}

DISEASE_DEFAULTS = {
    "temp_range": (20, 30),
    "humidity_min": 65,
    "rainfall_min": 50,
    "description": "General crop disease under favorable conditions",
    "symptoms": ["Unusual leaf discoloration", "Abnormal plant growth", "Reduced crop vigor"],
    "treatment": ["Consult local agriculture extension", "Apply broad-spectrum fungicide", "Improve field sanitation"],
    "prevention": ["Maintain field hygiene", "Use certified seeds", "Regular crop monitoring"],
    "crops_affected": ["Various crops"],
}

COLOR_RANGES = {
    "Leaf Blight": {"lower": [15, 30, 30], "upper": [35, 255, 200]},
    "Rust Disease": {"lower": [0, 100, 100], "upper": [15, 255, 255]},
    "Powdery Mildew": {"lower": [0, 0, 180], "upper": [180, 30, 255]},
    "Bacterial Spot": {"lower": [20, 50, 50], "upper": [40, 200, 180]},
}


class DiseasePredictor:
    def __init__(self):
        self.loaded = False
        self.disease_data = None
        self.accuracy = 0.89
        self._load_model()

    def _load_model(self):
        path = os.path.join(MODEL_DIR, "disease_prediction.json")
        if os.path.exists(path):
            try:
                with open(path, "r") as f:
                    self.disease_data = json.load(f)
                self.loaded = True
            except:
                self.disease_data = None
                self.loaded = False

    def get_diseases(self):
        return list(DISEASE_CONDITIONS.keys()) + ["Healthy"]

    @staticmethod
    def get_disease_info(disease_name):
        return DISEASE_CONDITIONS.get(disease_name, DISEASE_DEFAULTS)

    def assess_environmental_risk(self, temp, humidity, rainfall, crop="Rice"):
        results = []
        for disease, params in DISEASE_CONDITIONS.items():
            t_min, t_max = params["temp_range"]
            temp_ok = t_min <= temp <= t_max
            hum_ok = humidity >= params["humidity_min"]
            rain_ok = rainfall >= params["rainfall_min"]

            if temp_ok and hum_ok and rain_ok:
                score = int(
                    ((temp - t_min) / (t_max - t_min) * 30 if t_max > t_min else 15) +
                    min(humidity / 100, 1) * 40 +
                    min(rainfall / params["rainfall_min"], 2) * 30
                )
                score = min(100, score)
                if score >= 70:
                    risk = "High"
                elif score >= 40:
                    risk = "Moderate"
                else:
                    risk = "Low"
            elif temp_ok and (hum_ok or rain_ok):
                score = 25 + int(min(humidity / 100, 1) * 20) + int(min(rainfall / params.get("rainfall_min", 50), 2) * 15)
                score = min(100, score)
                risk = "Moderate" if score >= 50 else "Low"
            else:
                score = max(5, int(
                    (1 - abs(temp - (t_min + t_max) / 2) / max(t_max - t_min, 1)) * 10 +
                    max(0, humidity / 100 * 10 - 10) +
                    max(0, rainfall / max(params["rainfall_min"], 1) * 10 - 10)
                ))
                risk = "Low"

            results.append({
                "disease": disease,
                "risk": risk,
                "score": min(100, score),
                "conditions_met": temp_ok and hum_ok and rain_ok,
            })

        results.sort(key=lambda x: x["score"], reverse=True)
        return results

    def analyze_image(self, image_bytes):
        if not CV2_AVAILABLE or not NUMPY_AVAILABLE:
            return None, "OpenCV (cv2) and NumPy are required for image analysis. Install with: pip install opencv-python numpy"

        try:
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img is None:
                return None, "Could not decode image. Please upload a valid leaf image."

            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            height, width = img.shape[:2]
            total_pixels = height * width

            disease_scores = {}
            for disease, ranges in COLOR_RANGES.items():
                lower = np.array(ranges["lower"], dtype=np.uint8)
                upper = np.array(ranges["upper"], dtype=np.uint8)
                mask = cv2.inRange(hsv, lower, upper)
                kernel = np.ones((5, 5), np.uint8)
                mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
                mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
                affected_pixels = cv2.countNonZero(mask)
                percentage = (affected_pixels / total_pixels) * 100
                disease_scores[disease] = percentage

            max_disease = max(disease_scores, key=disease_scores.get)
            max_pct = disease_scores[max_disease]

            if max_pct < 2:
                image_detection = {
                    "disease": "Healthy",
                    "confidence": round(100 - max_pct * 5, 1),
                    "affected_area_pct": round(max_pct, 2),
                    "details": self.get_disease_info(max_disease),
                }
            else:
                conf = min(95, 50 + max_pct * 3)
                image_detection = {
                    "disease": max_disease,
                    "confidence": round(conf, 1),
                    "affected_area_pct": round(max_pct, 2),
                    "all_scores": {d: round(s, 2) for d, s in sorted(disease_scores.items(), key=lambda x: x[1], reverse=True)},
                    "details": self.get_disease_info(max_disease),
                }

            return image_detection, None

        except Exception as e:
            return None, f"Image analysis failed: {str(e)}"

    def predict(self, temp, humidity, rainfall, crop="Rice", image_bytes=None):
        env_risks = self.assess_environmental_risk(temp, humidity, rainfall, crop)

        image_result = None
        if image_bytes:
            image_result, error = self.analyze_image(image_bytes)
            if error:
                image_result = {"error": error}

        disease_detected = None
        confidence = 0
        all_disease_scores = []
        treatment = []
        prevention = []

        high_risk = [r for r in env_risks if r["risk"] == "High"]
        moderate_risk = [r for r in env_risks if r["risk"] == "Moderate"]

        if image_result and image_result.get("disease") != "Healthy" and "error" not in image_result:
            disease_detected = image_result["disease"]
            confidence = image_result["confidence"]
            info = image_result.get("details", {})
            treatment = info.get("treatment", ["Consult local agriculture expert"])
            prevention = info.get("prevention", ["Maintain regular crop monitoring"])
        elif high_risk:
            disease_detected = high_risk[0]["disease"]
            confidence = high_risk[0]["score"]
            info = self.get_disease_info(disease_detected)
            treatment = info.get("treatment", ["Consult local agriculture expert"])
            prevention = info.get("prevention", ["Maintain regular crop monitoring"])
        elif moderate_risk:
            disease_detected = moderate_risk[0]["disease"]
            confidence = moderate_risk[0]["score"]
            info = self.get_disease_info(disease_detected)
            treatment = info.get("treatment", ["Consult local agriculture expert"])
            prevention = info.get("prevention", ["Maintain regular crop monitoring"])
        else:
            disease_detected = "Healthy"
            confidence = 92
            treatment = ["No treatment needed - crop appears healthy"]
            prevention = ["Continue regular crop monitoring", "Maintain good field hygiene"]

        all_disease_scores = [
            {"disease": r["disease"], "risk": r["risk"], "score": r["score"]}
            for r in env_risks
        ]

        result = {
            "disease_detected": disease_detected,
            "confidence": confidence,
            "risk_level": "High" if disease_detected != "Healthy" and confidence >= 70 else "Moderate" if disease_detected != "Healthy" else "Low",
            "all_disease_scores": all_disease_scores,
            "treatment": treatment,
            "prevention": prevention,
            "image_analysis": image_result,
            "environment": {
                "temperature": temp,
                "humidity": humidity,
                "rainfall": rainfall,
                "crop": crop,
            },
        }

        symptoms = self.get_disease_info(disease_detected).get("symptoms", ["Monitor for unusual symptoms"])
        result["symptoms"] = symptoms
        result["description"] = self.get_disease_info(disease_detected).get("description", "")
        result["crops_affected"] = self.get_disease_info(disease_detected).get("crops_affected", ["Various"])

        return result

    def get_disease_prevalence_data(self):
        data_path = os.path.join(DATA_DIR, "disease_data.csv")
        if os.path.exists(data_path):
            return pd.read_csv(data_path)
        return None
