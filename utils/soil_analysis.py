import os
import pandas as pd
import numpy as np

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

NUTRIENT_RANGES = {
    "Nitrogen":    {"deficient": (0, 40),    "optimal": (40, 80),    "excessive": (80, 200)},
    "Phosphorus":  {"deficient": (0, 30),    "optimal": (30, 60),    "excessive": (60, 150)},
    "Potassium":   {"deficient": (0, 25),    "optimal": (25, 55),    "excessive": (55, 150)},
    "OrganicCarbon": {"deficient": (0, 0.5), "optimal": (0.5, 1.5), "excessive": (1.5, 5.0)},
}

PH_RANGES = {
    "Acidic": (0, 6.0), "Slightly Acidic": (6.0, 6.5),
    "Neutral": (6.5, 7.3), "Slightly Alkaline": (7.3, 8.0), "Alkaline": (8.0, 14)
}

SOIL_TEXTURE_GUIDE = {
    "Clay": "Excellent water retention, heavy to work, good nutrient holding",
    "Clay Loam": "Good balance, moderate drainage, fertile",
    "Loamy": "Ideal texture, best for most crops, good drainage and nutrients",
    "Sandy Loam": "Good drainage, easy to work, moderate fertility",
    "Sandy": "Poor water retention, low nutrients, drains quickly"
}

CROP_SUITABILITY_BY_PH = {
    "Rice": (5.5, 7.0), "Wheat": (6.0, 7.5), "Maize": (5.8, 7.0),
    "Sugarcane": (5.5, 7.0), "Cotton": (5.5, 7.5), "Gram": (6.0, 7.5),
    "Barley": (6.5, 8.0), "Groundnut": (5.5, 7.0), "Soybean": (6.0, 7.0),
    "Turmeric": (5.5, 6.8), "Mustard": (6.0, 7.5)
}


class SoilAnalyzer:
    @staticmethod
    def classify_ph(value):
        for label, (lo, hi) in PH_RANGES.items():
            if lo <= value < hi:
                return label
        return "Unknown"

    @staticmethod
    def classify_nutrient(value, nutrient):
        ranges = NUTRIENT_RANGES.get(nutrient)
        if not ranges:
            return "Unknown"
        if ranges["deficient"][0] <= value < ranges["deficient"][1]:
            return "Deficient"
        elif ranges["optimal"][0] <= value < ranges["optimal"][1]:
            return "Optimal"
        else:
            return "Excessive"

    @staticmethod
    def compute_quality_score(n, p, k, ph, oc):
        score = 0
        if 6.0 <= ph <= 7.5:
            score += 20
        elif 5.5 <= ph < 6.0 or 7.5 < ph <= 8.0:
            score += 10
        if oc >= 1.0:
            score += 20
        elif oc >= 0.5:
            score += 10
        if 40 <= n <= 90:
            score += 20
        if 30 <= p <= 70:
            score += 20
        if 25 <= k <= 60:
            score += 20
        return min(score, 100)

    @staticmethod
    def compute_fertility_score(n, p, k, oc):
        score = 0
        if 60 <= n <= 90:
            score += 25
        elif 40 <= n < 60:
            score += 15
        if 40 <= p <= 70:
            score += 25
        elif 25 <= p < 40:
            score += 15
        if 35 <= k <= 60:
            score += 25
        elif 20 <= k < 35:
            score += 15
        if 0.8 <= oc <= 1.8:
            score += 25
        elif 0.4 <= oc < 0.8:
            score += 15
        return min(score, 100)

    @staticmethod
    def classify_soil_type(sand, silt, clay):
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

    @staticmethod
    def get_quality_label(score):
        if score >= 80:
            return "Excellent"
        elif score >= 60:
            return "Good"
        elif score >= 40:
            return "Average"
        elif score >= 20:
            return "Poor"
        return "Very Poor"

    @staticmethod
    def get_fertility_label(score):
        if score >= 80:
            return "Very Fertile"
        elif score >= 60:
            return "Fertile"
        elif score >= 40:
            return "Moderately Fertile"
        elif score >= 20:
            return "Low Fertility"
        return "Poor"

    def analyze(self, n, p, k, ph, oc, sand=40, silt=30, clay=30):
        soil_type = self.classify_soil_type(sand, silt, clay)
        quality_score = self.compute_quality_score(n, p, k, ph, oc)
        fertility_score = self.compute_fertility_score(n, p, k, oc)

        quality_label = self.get_quality_label(quality_score)
        fertility_label = self.get_fertility_label(fertility_score)

        ph_category = self.classify_ph(ph)

        n_status = self.classify_nutrient(n, "Nitrogen")
        p_status = self.classify_nutrient(p, "Phosphorus")
        k_status = self.classify_nutrient(k, "Potassium")
        oc_status = self.classify_nutrient(oc, "OrganicCarbon")

        nutrient_issues = sum(
            1 for s in [n_status, p_status, k_status, oc_status] if s != "Optimal"
        )
        health_pct = max(0, (1 - nutrient_issues / 4) * 100)

        if health_pct >= 80:
            overall_health = "Healthy"
        elif health_pct >= 50:
            overall_health = "Needs Attention"
        else:
            overall_health = "Requires Intervention"

        recommendations = self._generate_recommendations(
            n_status, p_status, k_status, oc_status, ph_category, soil_type, overall_health
        )

        suitable_crops = self._get_suitable_crops(ph)

        return {
            "soil_type": soil_type,
            "texture_guide": SOIL_TEXTURE_GUIDE.get(soil_type, ""),
            "quality_score": quality_score,
            "quality_label": quality_label,
            "fertility_score": fertility_score,
            "fertility_label": fertility_label,
            "ph_category": ph_category,
            "ph_value": ph,
            "overall_health": overall_health,
            "health_percentage": round(health_pct, 1),
            "nutrients": {
                "Nitrogen": {"value": n, "status": n_status},
                "Phosphorus": {"value": p, "status": p_status},
                "Potassium": {"value": k, "status": k_status},
                "Organic Carbon": {"value": oc, "status": oc_status},
            },
            "recommendations": recommendations,
            "suitable_crops": suitable_crops,
        }

    def _generate_recommendations(self, n_status, p_status, k_status, oc_status, ph_category, soil_type, overall_health):
        recs = []

        if overall_health == "Healthy":
            recs.append("Soil is healthy. Continue with regular maintenance.")
        elif overall_health == "Needs Attention":
            recs.append("Some nutrients need adjustment before planting.")
        else:
            recs.append("Significant soil issues detected. Consider remediation before cultivation.")

        nutrient_advice = {
            ("Nitrogen", "Deficient"): "Apply urea or nitrogen-rich fertilizer",
            ("Nitrogen", "Excessive"): "Reduce nitrogen application, use low-N fertilizer",
            ("Phosphorus", "Deficient"): "Add superphosphate or bone meal",
            ("Phosphorus", "Excessive"): "Avoid phosphate fertilizers temporarily",
            ("Potassium", "Deficient"): "Apply potash or wood ash",
            ("Potassium", "Excessive"): "Reduce potash application",
            ("Organic Carbon", "Deficient"): "Add compost or farmyard manure",
            ("Organic Carbon", "Excessive"): "Good organic matter, maintain with light composting",
        }

        for (nutrient, status), advice in nutrient_advice.items():
            if locals().get(f"{nutrient.lower().replace(' ', '_')}_status") != status:
                pass

        status_map = {
            "Nitrogen": n_status, "Phosphorus": p_status, "Potassium": k_status,
            "Organic Carbon": oc_status
        }
        for nutrient, status in status_map.items():
            if status != "Optimal":
                key = (nutrient, status)
                if key in nutrient_advice:
                    recs.append(nutrient_advice[key])

        if ph_category == "Acidic":
            recs.append("Apply lime to raise soil pH toward neutral")
        elif ph_category == "Alkaline":
            recs.append("Add sulfur or organic matter to lower pH")

        if soil_type == "Sandy":
            recs.append("Increase organic matter to improve water retention")
        elif soil_type == "Clay":
            recs.append("Add gypsum or compost to improve drainage")

        return recs

    @staticmethod
    def _get_suitable_crops(ph):
        suitable = []
        for crop, (lo, hi) in CROP_SUITABILITY_BY_PH.items():
            if lo <= ph <= hi:
                suitable.append(crop)
        return suitable
