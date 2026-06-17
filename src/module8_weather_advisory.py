import os
import json
import pandas as pd
import numpy as np

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

SEASON_CROPS = {
    "Rabi":    ["Wheat", "Barley", "Gram", "Mustard"],
    "Summer":  ["Cotton", "Groundnut", "Sugarcane"],
    "Monsoon": ["Rice", "Maize", "Sugarcane", "Turmeric"],
    "Autumn":  ["Rice", "Soybean", "Maize", "Groundnut"],
}

SEASON_ACTIVITIES = {
    "Rabi":    "Sowing in Oct-Dec, Harvesting in Mar-Apr",
    "Summer":  "Suitable for heat-tolerant crops, ensure irrigation",
    "Monsoon": "Ideal for paddy and water-intensive crops",
    "Autumn":  "Harvesting season for Kharif crops, sowing for Rabi",
}

TEMP_RANGES = {
    "Freezing":      (0, 10),
    "Cold":          (10, 18),
    "Moderate":      (18, 28),
    "Warm":          (28, 35),
    "Hot":           (35, 50),
}

HUMIDITY_RANGES = {
    "Very Dry":   (0, 30),
    "Dry":        (30, 50),
    "Moderate":   (50, 65),
    "Humid":      (65, 80),
    "Very Humid": (80, 100),
}

RAINFALL_RANGES = {
    "Dry":       (0, 10),
    "Light":     (10, 40),
    "Moderate":  (40, 80),
    "Heavy":     (80, 150),
    "Extreme":   (150, 1000),
}

WIND_RANGES = {
    "Calm":     (0, 8),
    "Moderate": (8, 16),
    "Windy":    (16, 25),
    "Stormy":   (25, 100),
}

CROP_WEATHER_REQUIREMENTS = {
    "Rice":      {"temp_min": 22, "temp_max": 35, "rain_min": 150, "rain_max": 300},
    "Wheat":     {"temp_min": 12, "temp_max": 22, "rain_min": 50,  "rain_max": 120},
    "Maize":     {"temp_min": 18, "temp_max": 28, "rain_min": 80,  "rain_max": 160},
    "Sugarcane": {"temp_min": 25, "temp_max": 38, "rain_min": 200, "rain_max": 350},
    "Cotton":    {"temp_min": 22, "temp_max": 35, "rain_min": 60,  "rain_max": 130},
    "Gram":      {"temp_min": 15, "temp_max": 28, "rain_min": 40,  "rain_max": 80},
    "Barley":    {"temp_min": 10, "temp_max": 22, "rain_min": 20,  "rain_max": 60},
    "Groundnut": {"temp_min": 18, "temp_max": 28, "rain_min": 100, "rain_max": 180},
    "Soybean":   {"temp_min": 20, "temp_max": 32, "rain_min": 120, "rain_max": 210},
    "Turmeric":  {"temp_min": 22, "temp_max": 32, "rain_min": 150, "rain_max": 250},
    "Mustard":   {"temp_min": 15, "temp_max": 28, "rain_min": 80,  "rain_max": 160},
}

DISEASE_WEATHER_RISK = {
    "Leaf Blight":     {"temp_range": (22, 30), "humidity_min": 80, "rain_min": 80},
    "Powdery Mildew":  {"temp_range": (15, 25), "humidity_min": 60, "rain_min": 30},
    "Rust Disease":    {"temp_range": (18, 28), "humidity_min": 75, "rain_min": 60},
    "Bacterial Spot":  {"temp_range": (25, 35), "humidity_min": 75, "rain_min": 100},
}

WEATHER_ADVISORY_RULES = [
    {"condition": "Stormy", "risk": "High", "advice": "Avoid outdoor farming activities. Secure livestock and equipment."},
    {"condition": "Rainy", "risk": "Moderate", "advice": "Delay sowing if heavy. Good for transplanting paddy."},
    {"condition": "Hot", "risk": "Moderate", "advice": "Increase irrigation frequency. Protect crops from heat stress."},
    {"condition": "Cloudy", "risk": "Low", "advice": "Suitable for most farming activities."},
    {"condition": "Clear", "risk": "Low", "advice": "Ideal for sowing, harvesting, and pesticide application."},
]


def load_weather_data():
    path = os.path.join(DATA_DIR, "weather_data.csv")
    if not os.path.exists(path):
        print("Weather data not found. Run data_collection.py first.")
        return None
    df = pd.read_csv(path, parse_dates=["Date"])
    print(f"Loaded weather data: {df.shape[0]} rows, {df.shape[1]} columns")
    print(f"  Date range: {df['Date'].min()} to {df['Date'].max()}")
    print(f"  Seasons: {df['Season'].value_counts().to_dict()}")
    return df


def classify_temperature(temp):
    for label, (lo, hi) in TEMP_RANGES.items():
        if lo <= temp < hi:
            return label
    return "Extreme"


def classify_humidity(humidity):
    for label, (lo, hi) in HUMIDITY_RANGES.items():
        if lo <= humidity < hi:
            return label
    return "Extreme"


def classify_rainfall(rainfall):
    for label, (lo, hi) in RAINFALL_RANGES.items():
        if lo <= rainfall < hi:
            return label
    return "Extreme"


def classify_wind(wind_speed):
    for label, (lo, hi) in WIND_RANGES.items():
        if lo <= wind_speed < hi:
            return label
    return "Extreme"


def assess_weather_risk(row):
    risk_score = 0
    factors = []

    condition = str(row.get("WeatherCondition", "Clear"))
    if condition == "Stormy":
        risk_score += 3
        factors.append("Stormy weather")
    elif condition == "Rainy":
        risk_score += 2
        factors.append("Rainy weather")
    elif condition == "Hot":
        risk_score += 2
        factors.append("Hot weather")
    elif condition == "Cloudy":
        risk_score += 1
        factors.append("Cloudy weather")

    temp = row.get("Temperature", 25)
    if temp > 38:
        risk_score += 2
        factors.append("Extreme heat")
    elif temp < 10:
        risk_score += 2
        factors.append("Cold stress")
    elif temp > 32:
        risk_score += 1
        factors.append("High temperature")

    rainfall = row.get("Rainfall", 0)
    if rainfall > 200:
        risk_score += 3
        factors.append("Extreme rainfall")
    elif rainfall > 100:
        risk_score += 1
        factors.append("Heavy rainfall")

    wind = row.get("WindSpeed", 0)
    if wind > 20:
        risk_score += 2
        factors.append("Strong winds")
    elif wind > 15:
        risk_score += 1
        factors.append("Moderate winds")

    humidity = row.get("Humidity", 50)
    if humidity > 85:
        risk_score += 1
        factors.append("High humidity")

    if risk_score >= 5:
        level = "High"
    elif risk_score >= 3:
        level = "Moderate"
    else:
        level = "Low"

    return level, risk_score, factors


def get_weather_advice(condition, risk_level):
    for rule in WEATHER_ADVISORY_RULES:
        if rule["condition"] == condition:
            return rule["advice"]
    if risk_level == "High":
        return "Exercise caution. Check local weather alerts before planning activities."
    elif risk_level == "Moderate":
        return "Proceed with care. Monitor weather changes."
    return "Weather conditions are favorable for farming activities."


def get_farming_recommendations(temp, humidity, rainfall, wind_speed, season, condition, risk_level):
    recs = []

    if risk_level == "High":
        recs.append("[!!] Postpone non-essential farming activities")
    elif risk_level == "Low":
        recs.append("[OK] Conditions favorable for farming operations")

    if temp > 35:
        recs.append("[WATER] Increase irrigation frequency to prevent heat stress")
        recs.append("[MULCH] Apply mulch to retain soil moisture")
    elif temp < 15:
        recs.append("[COLD] Protect sensitive crops with row covers or cold frames")
        recs.append("[PLANT] Delay planting of heat-loving crops")

    if rainfall > 100:
        recs.append("[DRAIN] Ensure proper drainage in fields")
        recs.append("[BED] Consider raised bed planting for water-sensitive crops")
    elif rainfall < 20 and temp > 28:
        recs.append("[IRRIGATE] Schedule irrigation - insufficient rainfall detected")

    if humidity > 80:
        recs.append("[!] Monitor for fungal diseases due to high humidity")
        recs.append("[AIR] Improve air circulation around plants")
    elif humidity < 35:
        recs.append("[MIST] Increase humidity around crops through light irrigation")

    if wind_speed > 20:
        recs.append("[WIND] Secure greenhouses and protect young plants from wind damage")
        recs.append("[BREAK] Use windbreaks to shield crops")
    elif wind_speed > 15:
        recs.append("[SPRAY] Avoid pesticide spraying in windy conditions")

    suitable_crops = SEASON_CROPS.get(season, [])
    if suitable_crops:
        recs.append(f"[CROP] Suitable crops for {season} season: {', '.join(suitable_crops)}")
        recs.append(f"[CALENDAR] Season info: {SEASON_ACTIVITIES.get(season, '')}")

    return recs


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


def analyze_weather_record(row):
    analysis = {
        "date": str(row["Date"]) if hasattr(row, "Date") else "N/A",
        "Temperature": {"value": row.get("Temperature", 0), "category": classify_temperature(row.get("Temperature", 0))},
        "Humidity": {"value": row.get("Humidity", 0), "category": classify_humidity(row.get("Humidity", 0))},
        "Rainfall": {"value": row.get("Rainfall", 0), "category": classify_rainfall(row.get("Rainfall", 0))},
        "WindSpeed": {"value": row.get("WindSpeed", 0), "category": classify_wind(row.get("WindSpeed", 0))},
        "Season": row.get("Season", "Unknown"),
        "WeatherCondition": row.get("WeatherCondition", "Clear"),
    }

    risk_level, risk_score, risk_factors = assess_weather_risk(row)
    analysis["risk_level"] = risk_level
    analysis["risk_score"] = risk_score
    analysis["risk_factors"] = risk_factors

    analysis["advisory"] = get_weather_advice(row.get("WeatherCondition", "Clear"), risk_level)

    temp = row.get("Temperature", 25)
    humidity = row.get("Humidity", 50)
    rainfall = row.get("Rainfall", 0)
    wind_speed = row.get("WindSpeed", 0)
    season = row.get("Season", "Unknown")
    condition = row.get("WeatherCondition", "Clear")

    analysis["recommendations"] = get_farming_recommendations(
        temp, humidity, rainfall, wind_speed, season, condition, risk_level
    )

    disease_risks = check_disease_risk(temp, humidity, rainfall)
    analysis["disease_risks"] = disease_risks

    return analysis


def analyze_all_weather(df):
    print(f"\n--- Analyzing {len(df)} Weather Records ---")
    all_analyses = []
    for idx, row in df.iterrows():
        analysis = analyze_weather_record(row)
        all_analyses.append(analysis)

    summary = summarize_analyses(all_analyses)
    return all_analyses, summary


def summarize_analyses(analyses):
    summary = {"total_records": len(analyses)}

    risk_counts = {"Low": 0, "Moderate": 0, "High": 0}
    season_counts = {}
    condition_counts = {}
    temp_categories = {}
    humidity_categories = {}
    rainfall_categories = {}
    wind_categories = {}
    disease_risk_counts = {}

    for a in analyses:
        rl = a.get("risk_level", "Low")
        risk_counts[rl] = risk_counts.get(rl, 0) + 1

        s = a.get("Season", "Unknown")
        season_counts[s] = season_counts.get(s, 0) + 1

        c = a.get("WeatherCondition", "Clear")
        condition_counts[c] = condition_counts.get(c, 0) + 1

        tc = a["Temperature"]["category"]
        temp_categories[tc] = temp_categories.get(tc, 0) + 1

        hc = a["Humidity"]["category"]
        humidity_categories[hc] = humidity_categories.get(hc, 0) + 1

        rc = a["Rainfall"]["category"]
        rainfall_categories[rc] = rainfall_categories.get(rc, 0) + 1

        wc = a["WindSpeed"]["category"]
        wind_categories[wc] = wind_categories.get(wc, 0) + 1

        for dr in a.get("disease_risks", []):
            d = dr["disease"]
            if d not in disease_risk_counts:
                disease_risk_counts[d] = {"Low": 0, "Moderate": 0, "High": 0}
            disease_risk_counts[d][dr["risk"]] = disease_risk_counts[d].get(dr["risk"], 0) + 1

    summary["risk_distribution"] = risk_counts
    summary["season_distribution"] = season_counts
    summary["condition_distribution"] = condition_counts
    summary["temperature_distribution"] = temp_categories
    summary["humidity_distribution"] = humidity_categories
    summary["rainfall_distribution"] = rainfall_categories
    summary["wind_distribution"] = wind_categories
    summary["disease_risk_distribution"] = disease_risk_counts

    avg_temp = np.mean([a["Temperature"]["value"] for a in analyses])
    avg_humidity = np.mean([a["Humidity"]["value"] for a in analyses])
    avg_rainfall = np.mean([a["Rainfall"]["value"] for a in analyses])
    avg_wind = np.mean([a["WindSpeed"]["value"] for a in analyses])

    summary["avg_temperature"] = round(avg_temp, 1)
    summary["avg_humidity"] = round(avg_humidity, 1)
    summary["avg_rainfall"] = round(avg_rainfall, 1)
    summary["avg_wind_speed"] = round(avg_wind, 1)

    high_risk_pct = risk_counts["High"] / len(analyses) * 100 if len(analyses) > 0 else 0
    low_risk_pct = risk_counts["Low"] / len(analyses) * 100 if len(analyses) > 0 else 0
    summary["high_risk_pct"] = round(high_risk_pct, 1)
    summary["low_risk_pct"] = round(low_risk_pct, 1)

    return summary


def print_weather_analysis(analysis):
    print(f"\n{'='*55}")
    print(f"  WEATHER ADVISORY REPORT - {analysis['date']}")
    print(f"{'='*55}")
    print(f"  Season:    {analysis['Season']}")
    print(f"  Condition: {analysis['WeatherCondition']}")

    t = analysis["Temperature"]
    print(f"  Temp:      {t['value']}C ({t['category']})")

    h = analysis["Humidity"]
    print(f"  Humidity:  {h['value']}% ({h['category']})")

    r = analysis["Rainfall"]
    print(f"  Rainfall:  {r['value']}mm ({r['category']})")

    w = analysis["WindSpeed"]
    print(f"  Wind:      {w['value']} km/h ({w['category']})")

    risk = analysis["risk_level"]
    risk_icon = "[OK]" if risk == "Low" else "[!]" if risk == "Moderate" else "[!!]"
    print(f"\n  Weather Risk: {risk_icon} {risk} (Score: {analysis['risk_score']})")
    if analysis.get("risk_factors"):
        print(f"  Risk Factors:")
        for f in analysis["risk_factors"]:
            print(f"    • {f}")

    print(f"\n  Advisory: {analysis['advisory']}")

    if analysis.get("disease_risks"):
        print(f"\n  --- Disease Risk Assessment ---")
        for dr in analysis["disease_risks"]:
            icon = "[OK]" if dr["risk"] == "Low" else "[!]" if dr["risk"] == "Moderate" else "[!!]"
            print(f"  {icon} {dr['disease']:20s}: {dr['risk']:8s} ({dr['score']}%)")

    print(f"\n  --- Farming Recommendations ---")
    for rec in analysis.get("recommendations", []):
        print(f"  • {rec}")


def print_summary(summary):
    print(f"\n{'='*55}")
    print(f"  WEATHER ADVISORY SUMMARY")
    print(f"{'='*55}")
    print(f"  Total Records:       {summary['total_records']}")
    print(f"  Avg Temperature:     {summary.get('avg_temperature', 'N/A')} C")
    print(f"  Avg Humidity:        {summary.get('avg_humidity', 'N/A')}%")
    print(f"  Avg Rainfall:        {summary.get('avg_rainfall', 'N/A')} mm")
    print(f"  Avg Wind Speed:      {summary.get('avg_wind_speed', 'N/A')} km/h")
    print(f"  High Risk Days:      {summary.get('high_risk_pct', 'N/A')}%")
    print(f"  Low Risk Days:       {summary.get('low_risk_pct', 'N/A')}%")

    if "risk_distribution" in summary:
        print(f"\n  Risk Distribution:")
        for k, v in sorted(summary["risk_distribution"].items()):
            pct = v / summary['total_records'] * 100
            icon = "[OK]" if k == "Low" else "[!]" if k == "Moderate" else "[!!]"
            print(f"    {icon} {k:10s}: {v:4d} records ({pct:.0f}%)")

    if "condition_distribution" in summary:
        print(f"\n  Weather Conditions:")
        for k, v in sorted(summary["condition_distribution"].items(), key=lambda x: -x[1]):
            pct = v / summary['total_records'] * 100
            print(f"    {k:15s}: {v:4d} ({pct:.0f}%)")

    if "season_distribution" in summary:
        print(f"\n  Season Distribution:")
        for k, v in sorted(summary["season_distribution"].items()):
            print(f"    {k:10s}: {v:4d} records")

    if "disease_risk_distribution" in summary:
        print(f"\n  Disease Risk Distribution:")
        for disease, levels in sorted(summary["disease_risk_distribution"].items()):
            high = levels.get("High", 0)
            moderate = levels.get("Moderate", 0)
            low = levels.get("Low", 0)
            print(f"    {disease:20s}: High={high}, Moderate={moderate}, Low={low}")


def seasonal_analysis(df):
    print(f"\n--- Seasonal Weather Analysis ---")
    if "Season" not in df.columns:
        return

    for season in ["Rabi", "Summer", "Monsoon", "Autumn"]:
        sdf = df[df["Season"] == season]
        if len(sdf) == 0:
            continue
        print(f"\n  {season} Season ({len(sdf)} records):")
        print(f"    Avg Temp: {sdf['Temperature'].mean():.1f}C  "
              f"(Range: {sdf['Temperature'].min():.1f}-{sdf['Temperature'].max():.1f}C)")
        print(f"    Avg Humidity: {sdf['Humidity'].mean():.1f}%  "
              f"(Range: {sdf['Humidity'].min():.1f}-{sdf['Humidity'].max():.1f}%)")
        print(f"    Avg Rainfall: {sdf['Rainfall'].mean():.1f}mm  "
              f"(Range: {sdf['Rainfall'].min():.1f}-{sdf['Rainfall'].max():.1f}mm)")
        print(f"    Avg Wind Speed: {sdf['WindSpeed'].mean():.1f} km/h")
        high_risk = len(sdf[sdf["WeatherCondition"].isin(["Stormy"])])
        print(f"    High Risk Days: {high_risk}")
        crops = ", ".join(SEASON_CROPS.get(season, []))
        print(f"    Suitable Crops: {crops}")
        print(f"    Activity: {SEASON_ACTIVITIES.get(season, '')}")


def export_weather_report(analyses, summary):
    os.makedirs(MODEL_DIR, exist_ok=True)

    report_path = os.path.join(MODEL_DIR, "weather_advisory_report.json")
    report = {"summary": summary}
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"\n  Weather report saved: {report_path}")

    csv_path = os.path.join(DATA_DIR, "weather_analysis_results.csv")
    rows = []
    for a in analyses:
        rows.append({
            "date": a.get("date", ""),
            "season": a.get("Season", ""),
            "temperature": a["Temperature"]["value"],
            "temperature_category": a["Temperature"]["category"],
            "humidity": a["Humidity"]["value"],
            "humidity_category": a["Humidity"]["category"],
            "rainfall": a["Rainfall"]["value"],
            "rainfall_category": a["Rainfall"]["category"],
            "wind_speed": a["WindSpeed"]["value"],
            "wind_category": a["WindSpeed"]["category"],
            "weather_condition": a.get("WeatherCondition", ""),
            "risk_level": a.get("risk_level", ""),
            "risk_score": a.get("risk_score", 0),
        })
    result_df = pd.DataFrame(rows)
    result_df.to_csv(csv_path, index=False)
    print(f"  Analysis results saved: {csv_path} ({len(result_df)} rows)")


def predict_weather_advice():
    print("\n--- Interactive Weather Advisory ---")
    print("Enter current weather conditions:")
    try:
        temp = float(input("  Temperature (C): "))
        humidity = float(input("  Humidity (%): "))
        rainfall = float(input("  Rainfall (mm): "))
        wind_speed = float(input("  Wind Speed (km/h): "))
        print("  Seasons: Rabi, Summer, Monsoon, Autumn")
        season = input("  Season: ").strip().title()
        print("  Conditions: Clear, Cloudy, Rainy, Stormy, Hot")
        condition = input("  Weather Condition: ").strip().title()

        row = pd.Series({
            "Temperature": temp, "Humidity": humidity,
            "Rainfall": rainfall, "WindSpeed": wind_speed,
            "Season": season, "WeatherCondition": condition,
        })

        analysis = analyze_weather_record(row)
        print_weather_analysis(analysis)

    except Exception as e:
        print(f"Error: {e}")


def main():
    print("=" * 60)
    print("  AI SMART AGRICULTURE - MODULE 8: WEATHER ADVISORY SYSTEM")
    print("=" * 60)

    df = load_weather_data()
    if df is None:
        return

    print(f"  Columns: {list(df.columns)}")

    all_analyses, summary = analyze_all_weather(df)

    sample = all_analyses[0]
    print_weather_analysis(sample)

    print_summary(summary)

    seasonal_analysis(df)

    export_weather_report(all_analyses, summary)

    print(f"\n{'='*55}")
    print("  MODULE 8 SUMMARY")
    print(f"{'='*55}")
    print(f"  Records Analyzed:       {summary['total_records']}")
    print(f"  Avg Temperature:        {summary.get('avg_temperature', 'N/A')} C")
    print(f"  Avg Humidity:           {summary.get('avg_humidity', 'N/A')}%")
    print(f"  Avg Rainfall:           {summary.get('avg_rainfall', 'N/A')} mm")
    print(f"  Avg Wind Speed:         {summary.get('avg_wind_speed', 'N/A')} km/h")
    print(f"  Low Risk Days:          {summary.get('low_risk_pct', 'N/A')}%")
    print(f"  High Risk Days:         {summary.get('high_risk_pct', 'N/A')}%")
    print(f"  Reports saved:          models/weather_advisory_report.json")
    print(f"  Results saved:          data/weather_analysis_results.csv")
    print("  Module 8 - Weather Advisory System: COMPLETE")


def advise():
    print("Weather Advisory Engine Ready.")
    predict_weather_advice()


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "advise":
        advise()
    else:
        main()
