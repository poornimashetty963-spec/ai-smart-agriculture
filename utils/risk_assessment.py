import numpy as np

DISEASE_SEVERITY_MAP = {
    "Healthy": {"severity": 0, "label": "None"},
    "Low": {"severity": 1, "label": "Low"},
    "Moderate": {"severity": 2, "label": "Moderate"},
    "High": {"severity": 3, "label": "High"},
    "Severe": {"severity": 4, "label": "Severe"},
}

CROP_MARKET_PRICES = {
    "Rice": {"base": 22, "volatility": 0.15, "demand": "High", "seasonal_peak": "Nov-Dec"},
    "Wheat": {"base": 21, "volatility": 0.12, "demand": "High", "seasonal_peak": "Mar-Apr"},
    "Maize": {"base": 18, "volatility": 0.18, "demand": "Moderate", "seasonal_peak": "Sep-Oct"},
    "Sugarcane": {"base": 35, "volatility": 0.08, "demand": "Very High", "seasonal_peak": "Oct-Jan"},
    "Cotton": {"base": 65, "volatility": 0.22, "demand": "High", "seasonal_peak": "Oct-Dec"},
    "Gram": {"base": 55, "volatility": 0.14, "demand": "Moderate", "seasonal_peak": "Apr-May"},
    "Barley": {"base": 20, "volatility": 0.10, "demand": "Moderate", "seasonal_peak": "Mar-Apr"},
    "Groundnut": {"base": 58, "volatility": 0.16, "demand": "High", "seasonal_peak": "Nov-Jan"},
    "Soybean": {"base": 42, "volatility": 0.14, "demand": "High", "seasonal_peak": "Oct-Nov"},
    "Turmeric": {"base": 85, "volatility": 0.25, "demand": "Moderate", "seasonal_peak": "Feb-Mar"},
    "Mustard": {"base": 48, "volatility": 0.12, "demand": "Moderate", "seasonal_peak": "Mar-Apr"},
}

WATER_REQUIREMENT = {
    "Rice": 1200, "Wheat": 450, "Maize": 600, "Sugarcane": 2000,
    "Cotton": 700, "Gram": 350, "Barley": 400, "Groundnut": 500,
    "Soybean": 450, "Turmeric": 1500, "Mustard": 350,
}


class RiskAssessor:
    def assess_soil_risk(self, soil_analysis):
        if soil_analysis is None:
            return "Unknown", 0, []

        quality = soil_analysis.get("quality_score", 50)
        health = soil_analysis.get("health_percentage", 50)
        factors = []

        if quality < 40:
            level = "High"
            factors.append("Low soil quality score")
        elif quality < 60:
            level = "Moderate"
            factors.append("Average soil quality")
        else:
            level = "Low"

        if health < 50:
            if level != "High":
                level = "High"
            factors.append("Poor soil health (below 50%)")
        elif health < 80:
            if level == "Low":
                level = "Moderate"
            factors.append("Soil health needs attention")

        nutrients = soil_analysis.get("nutrients", {})
        deficient = [n for n, info in nutrients.items() if info.get("status") == "Deficient"]
        if deficient:
            factors.append(f"Deficient nutrients: {', '.join(deficient)}")
            if level == "Low":
                level = "Moderate"

        return level, quality, factors

    def assess_weather_risk(self, weather_data):
        if weather_data is None:
            return "Unknown", 0, []

        level = weather_data.get("risk_level", "Low")
        score = weather_data.get("risk_score", 0)
        factors = weather_data.get("risk_factors", [])

        return level, score, factors

    def assess_yield_risk(self, predicted_yield, crop):
        if predicted_yield is None or crop is None:
            return "Unknown", 0, []

        base_yields = {
            "Rice": 5.0, "Wheat": 4.2, "Maize": 3.8, "Sugarcane": 6.5,
            "Cotton": 3.0, "Gram": 2.2, "Barley": 2.8, "Groundnut": 3.5,
            "Soybean": 3.2, "Turmeric": 4.0, "Mustard": 2.5
        }

        base = base_yields.get(crop, 3.0)
        ratio = predicted_yield / base if base > 0 else 0
        factors = []

        if ratio < 0.5:
            level = "High"
            factors.append(f"Yield at {ratio*100:.0f}% of expected baseline ({base} tons/acre)")
        elif ratio < 0.8:
            level = "Moderate"
            factors.append(f"Yield at {ratio*100:.0f}% of expected baseline ({base} tons/acre)")
        else:
            level = "Low"
            factors.append(f"Yield at {ratio*100:.0f}% of expected baseline ({base} tons/acre)")

        score = max(0, min(10, int((1 - ratio) * 10)))
        return level, score, factors

    def assess_disease_risk(self, disease_data):
        if disease_data is None:
            return "Unknown", 0, []

        disease = disease_data.get("disease_detected", "Healthy")
        risk_level = disease_data.get("risk_level", "Low")
        confidence = disease_data.get("confidence", 0)
        factors = []

        if disease == "Healthy":
            return "Low", 0, ["No disease detected - crop is healthy"]

        sev = DISEASE_SEVERITY_MAP.get(risk_level, {"severity": 1})
        severity_val = sev["severity"]

        if severity_val >= 3:
            level = "High"
        elif severity_val >= 2:
            level = "Moderate"
        else:
            level = "Low"

        factors.append(f"{disease} detected with {confidence}% confidence")
        if severity_val >= 3:
            factors.append(f"{disease} requires immediate treatment")
        elif severity_val >= 2:
            factors.append(f"Monitor {disease} progression closely")

        score = min(10, severity_val * 3)
        return level, score, factors

    def assess_water_risk(self, rainfall, temperature, crop="Rice"):
        factors = []
        water_need = WATER_REQUIREMENT.get(crop, 500)

        if rainfall >= water_need:
            level = "Low"
            factors.append(f"Rainfall ({rainfall}mm) meets crop water requirement ({water_need}mm)")
        elif rainfall >= water_need * 0.6:
            level = "Moderate"
            factors.append(f"Rainfall ({rainfall}mm) is below crop requirement ({water_need}mm)")
            factors.append("Supplemental irrigation recommended")
        else:
            level = "High"
            factors.append(f"Rainfall ({rainfall}mm) severely below crop requirement ({water_need}mm)")
            factors.append("Irrigation essential for survival")

        if temperature > 35 and rainfall < water_need * 0.5:
            if level == "Low":
                level = "Moderate"
            factors.append("High temperature increases water stress")
            factors.append("Apply mulch and increase irrigation frequency")

        score_map = {"Low": 2, "Moderate": 5, "High": 8}
        score = score_map.get(level, 5)

        return level, score, factors

    def assess_market_risk(self, crop="Rice", predicted_yield=None, season="Monsoon"):
        factors = []
        market_info = CROP_MARKET_PRICES.get(crop, {"base": 30, "volatility": 0.15, "demand": "Moderate"})

        vol = market_info["volatility"]
        demand = market_info["demand"]

        if vol > 0.20:
            base_risk = "High"
            factors.append(f"High price volatility ({vol*100:.0f}%) for {crop}")
        elif vol > 0.12:
            base_risk = "Moderate"
            factors.append(f"Moderate price volatility ({vol*100:.0f}%) for {crop}")
        else:
            base_risk = "Low"
            factors.append(f"Stable market prices for {crop} ({vol*100:.0f}% volatility)")

        if demand == "Very High":
            factors.append("Very high market demand - favorable selling conditions")
            if base_risk != "Low":
                base_risk = "Low"
        elif demand == "High":
            factors.append("High market demand - good selling conditions")
        elif demand == "Moderate":
            factors.append("Moderate market demand - plan marketing strategy")
            if base_risk == "Low":
                base_risk = "Moderate"

        if predicted_yield is not None:
            base_yields = {
                "Rice": 5.0, "Wheat": 4.2, "Maize": 3.8, "Sugarcane": 6.5,
                "Cotton": 3.0, "Gram": 2.2, "Barley": 2.8, "Groundnut": 3.5,
                "Soybean": 3.2, "Turmeric": 4.0, "Mustard": 2.5
            }
            base = base_yields.get(crop, 3.0)
            if predicted_yield < base * 0.6:
                factors.append("Low expected yield reduces marketable surplus")
                if base_risk != "High":
                    base_risk = "Moderate"

        season_risk = {"Rabi": "Low", "Summer": "Moderate", "Monsoon": "Moderate", "Autumn": "Low"}
        s_risk = season_risk.get(season, "Low")
        if s_risk == "Moderate" and base_risk == "Low":
            base_risk = "Moderate"

        score_map = {"Low": 2, "Moderate": 5, "High": 8}
        score = score_map.get(base_risk, 5)

        return base_risk, score, factors

    def assess_overall_risk(self, soil_risk, weather_risk, yield_risk, disease_risk=None, water_risk=None, market_risk=None):
        risk_levels = {"Low": 0, "Moderate": 1, "High": 2, "Unknown": 0}
        risks = [risk_levels.get(r, 0) for r in [soil_risk, weather_risk, yield_risk]]

        if disease_risk:
            risks.append(risk_levels.get(disease_risk, 0))
        if water_risk:
            risks.append(risk_levels.get(water_risk, 0))
        if market_risk:
            risks.append(risk_levels.get(market_risk, 0))

        total = sum(risks)
        max_total = len(risks) * 2
        overall_score = int((total / max_total) * 100) if max_total > 0 else 0

        if total >= len(risks) * 1.5:
            overall_level = "High"
        elif total >= len(risks) * 0.8:
            overall_level = "Moderate"
        else:
            overall_level = "Low"

        risk_details = []
        for label, risk in [
            ("Soil Risk", soil_risk), ("Weather Risk", weather_risk), ("Yield Risk", yield_risk),
            ("Disease Risk", disease_risk), ("Water Risk", water_risk), ("Market Risk", market_risk),
        ]:
            if risk:
                color = {"Low": "#00C853", "Moderate": "#FFD54F", "High": "#FF5252", "Unknown": "#94A3B8"}.get(risk, "#94A3B8")
                risk_details.append({"category": label, "level": risk, "color": color})

        return overall_level, overall_score, risk_details
