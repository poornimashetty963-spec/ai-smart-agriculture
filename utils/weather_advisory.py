import os
import json
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

TEMP_RANGES = {
    "Freezing": (0, 10), "Cold": (10, 18), "Moderate": (18, 28),
    "Warm": (28, 35), "Hot": (35, 50)
}

HUMIDITY_RANGES = {
    "Very Dry": (0, 30), "Dry": (30, 50), "Moderate": (50, 65),
    "Humid": (65, 80), "Very Humid": (80, 100)
}

RAINFALL_RANGES = {
    "Dry": (0, 10), "Light": (10, 40), "Moderate": (40, 80),
    "Heavy": (80, 150), "Extreme": (150, 1000)
}

WIND_RANGES = {
    "Calm": (0, 8), "Moderate": (8, 16), "Windy": (16, 25), "Stormy": (25, 100)
}

SEASON_CROPS = {
    "Rabi": ["Wheat", "Barley", "Gram", "Mustard"],
    "Summer": ["Cotton", "Groundnut", "Sugarcane"],
    "Monsoon": ["Rice", "Maize", "Sugarcane", "Turmeric"],
    "Autumn": ["Rice", "Soybean", "Maize", "Groundnut"],
}

SEASON_ACTIVITIES = {
    "Rabi": "Sowing in Oct-Dec, Harvesting in Mar-Apr",
    "Summer": "Suitable for heat-tolerant crops, ensure irrigation",
    "Monsoon": "Ideal for paddy and water-intensive crops",
    "Autumn": "Harvesting season for Kharif crops, sowing for Rabi",
}

DISEASE_WEATHER_RISK = {
    "Leaf Blight": {"temp_range": (22, 30), "humidity_min": 80, "rain_min": 80},
    "Powdery Mildew": {"temp_range": (15, 25), "humidity_min": 60, "rain_min": 30},
    "Rust Disease": {"temp_range": (18, 28), "humidity_min": 75, "rain_min": 60},
    "Bacterial Spot": {"temp_range": (25, 35), "humidity_min": 75, "rain_min": 100},
}

class WeatherAdvisor:
    @staticmethod
    def classify_temperature(temp):
        for label, (lo, hi) in TEMP_RANGES.items():
            if lo <= temp < hi:
                return label
        return "Extreme"

    @staticmethod
    def classify_humidity(humidity):
        for label, (lo, hi) in HUMIDITY_RANGES.items():
            if lo <= humidity < hi:
                return label
        return "Extreme"

    @staticmethod
    def classify_rainfall(rainfall):
        for label, (lo, hi) in RAINFALL_RANGES.items():
            if lo <= rainfall < hi:
                return label
        return "Extreme"

    @staticmethod
    def classify_wind(wind_speed):
        for label, (lo, hi) in WIND_RANGES.items():
            if lo <= wind_speed < hi:
                return label
        return "Extreme"

    @staticmethod
    def assess_weather_risk(temp, humidity, rainfall, wind_speed, condition):
        risk_score = 0
        factors = []

        condition_risks = {"Stormy": 3, "Rainy": 2, "Hot": 2, "Cloudy": 1}
        risk_score += condition_risks.get(condition, 0)
        if condition in condition_risks:
            factors.append(f"{condition} weather")

        if temp > 38:
            risk_score += 2; factors.append("Extreme heat")
        elif temp < 10:
            risk_score += 2; factors.append("Cold stress")
        elif temp > 32:
            risk_score += 1; factors.append("High temperature")

        if rainfall > 200:
            risk_score += 3; factors.append("Extreme rainfall")
        elif rainfall > 100:
            risk_score += 1; factors.append("Heavy rainfall")

        if wind_speed > 20:
            risk_score += 2; factors.append("Strong winds")
        elif wind_speed > 15:
            risk_score += 1; factors.append("Moderate winds")

        if humidity > 85:
            risk_score += 1; factors.append("High humidity")

        if risk_score >= 5:
            level = "High"
        elif risk_score >= 3:
            level = "Moderate"
        else:
            level = "Low"

        return level, risk_score, factors

    @staticmethod
    def get_advisory(condition, risk_level):
        advisory_rules = {
            "Stormy": "Avoid outdoor farming activities. Secure livestock and equipment.",
            "Rainy": "Delay sowing if heavy. Good for transplanting paddy.",
            "Hot": "Increase irrigation frequency. Protect crops from heat stress.",
            "Cloudy": "Suitable for most farming activities.",
            "Clear": "Ideal for sowing, harvesting, and pesticide application.",
        }
        if condition in advisory_rules:
            return advisory_rules[condition]
        if risk_level == "High":
            return "Exercise caution. Check local weather alerts before planning activities."
        elif risk_level == "Moderate":
            return "Proceed with care. Monitor weather changes."
        return "Weather conditions are favorable for farming activities."

    @staticmethod
    def check_disease_risk(temp, humidity, rainfall):
        risks = []
        for disease, params in DISEASE_WEATHER_RISK.items():
            t_min, t_max = params["temp_range"]
            if t_min <= temp <= t_max and humidity >= params["humidity_min"] and rainfall >= params["rain_min"]:
                risk_pct = min(100, int(
                    ((temp - t_min) / (t_max - t_min)) * 30 +
                    min(humidity / 100, 1) * 40 +
                    min(rainfall / params["rain_min"], 2) * 30
                ))
                if risk_pct >= 60:
                    risks.append({"disease": disease, "risk": "High", "score": risk_pct})
                elif risk_pct >= 30:
                    risks.append({"disease": disease, "risk": "Moderate", "score": risk_pct})
                else:
                    risks.append({"disease": disease, "risk": "Low", "score": risk_pct})
        return risks

    @staticmethod
    def get_farming_recommendations(temp, humidity, rainfall, wind_speed, season, condition, risk_level):
        recs = []

        if risk_level == "High":
            recs.append("Postpone non-essential farming activities")
        elif risk_level == "Low":
            recs.append("Conditions favorable for farming operations")

        if temp > 35:
            recs.append("Increase irrigation frequency to prevent heat stress")
            recs.append("Apply mulch to retain soil moisture")
        elif temp < 15:
            recs.append("Protect sensitive crops with row covers or cold frames")
            recs.append("Delay planting of heat-loving crops")

        if rainfall > 100:
            recs.append("Ensure proper drainage in fields")
            recs.append("Consider raised bed planting for water-sensitive crops")
        elif rainfall < 20 and temp > 28:
            recs.append("Schedule irrigation - insufficient rainfall detected")

        if humidity > 80:
            recs.append("Monitor for fungal diseases due to high humidity")
            recs.append("Improve air circulation around plants")
        elif humidity < 35:
            recs.append("Increase humidity around crops through light irrigation")

        if wind_speed > 20:
            recs.append("Secure greenhouses and protect young plants from wind damage")
            recs.append("Use windbreaks to shield crops")
        elif wind_speed > 15:
            recs.append("Avoid pesticide spraying in windy conditions")

        suitable_crops = SEASON_CROPS.get(season, [])
        if suitable_crops:
            recs.append(f"Suitable crops for {season} season: {', '.join(suitable_crops)}")
            recs.append(f"Season info: {SEASON_ACTIVITIES.get(season, '')}")

        return recs

    def analyze(self, temp, humidity, rainfall, wind_speed, season, condition):
        temp_cat = self.classify_temperature(temp)
        humid_cat = self.classify_humidity(humidity)
        rain_cat = self.classify_rainfall(rainfall)
        wind_cat = self.classify_wind(wind_speed)

        risk_level, risk_score, risk_factors = self.assess_weather_risk(temp, humidity, rainfall, wind_speed, condition)
        advisory = self.get_advisory(condition, risk_level)
        disease_risks = self.check_disease_risk(temp, humidity, rainfall)
        recommendations = self.get_farming_recommendations(temp, humidity, rainfall, wind_speed, season, condition, risk_level)

        return {
            "temperature": {"value": temp, "category": temp_cat},
            "humidity": {"value": humidity, "category": humid_cat},
            "rainfall": {"value": rainfall, "category": rain_cat},
            "wind_speed": {"value": wind_speed, "category": wind_cat},
            "season": season,
            "condition": condition,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "risk_factors": risk_factors,
            "advisory": advisory,
            "disease_risks": disease_risks,
            "recommendations": recommendations,
            "suitable_crops": SEASON_CROPS.get(season, []),
            "season_activity": SEASON_ACTIVITIES.get(season, ""),
        }
