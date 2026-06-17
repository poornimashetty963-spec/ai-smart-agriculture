import os
import sys
import json
from flask import Flask, request, jsonify
from flask_cors import CORS

sys.path.insert(0, os.path.dirname(__file__))

from utils.crop_predictor import CropPredictor
from utils.yield_predictor import YieldPredictor
from utils.soil_analysis import SoilAnalyzer
from utils.disease_predictor import DiseasePredictor
from utils.weather_advisory import WeatherAdvisor
from utils.farming_advisor import FarmingAdvisor
from utils.risk_assessment import RiskAssessor
from utils.farm_database import FarmDatabase

app = Flask(__name__)
CORS(app)

crop_predictor = CropPredictor()
yield_predictor = YieldPredictor()
soil_analyzer = SoilAnalyzer()
disease_predictor = DiseasePredictor()
weather_advisor = WeatherAdvisor()
farming_advisor = FarmingAdvisor()
risk_assessor = RiskAssessor()
db = FarmDatabase()

REQUIRED_FIELDS_CROP = ["Nitrogen", "Phosphorus", "Potassium", "Temperature", "Humidity", "pH", "Rainfall"]
REQUIRED_FIELDS_YIELD = ["Crop", "Nitrogen", "Phosphorus", "Potassium", "Temperature", "Humidity", "pH", "Rainfall"]
REQUIRED_FIELDS_SOIL = ["Nitrogen", "Phosphorus", "Potassium", "pH", "OrganicCarbon"]


def validate_fields(data, required):
    if data is None:
        return {"error": "Request body is required"}, 400
    for f in required:
        if f not in data:
            return {"error": f"Missing required field: {f}"}, 400
    return None


@app.route("/")
def index():
    return jsonify({
        "service": "AI Smart Agriculture Advisory System",
        "version": "1.0",
        "status": "running",
        "endpoints": {
            "crop_recommend": "/api/crop-recommend",
            "yield_predict": "/api/yield-predict",
            "soil_analyze": "/api/soil-analyze",
            "disease_predict": "/api/disease-predict",
            "weather_advisory": "/api/weather-advisory",
            "farming_recommend": "/api/farming-recommend",
            "risk_assess": "/api/risk-assess",
            "weather_current": "/api/weather/current?city=CityName",
            "history": "/api/history/<table>",
            "farm_info": "/api/farm-info",
            "health": "/api/health",
        }
    })


@app.route("/api/crop-recommend", methods=["POST"])
def crop_recommend():
    data = request.get_json()
    err = validate_fields(data, REQUIRED_FIELDS_CROP)
    if err:
        return jsonify(err[0]), err[1]

    n = data["Nitrogen"]
    p = data["Phosphorus"]
    k = data["Potassium"]
    temp = data["Temperature"]
    humidity = data["Humidity"]
    ph = data["pH"]
    rainfall = data["Rainfall"]

    try:
        top3, all_scores = crop_predictor.predict(n, p, k, temp, humidity, ph, rainfall)
        result = {
            "recommended_crop": top3[0]["crop"],
            "confidence": top3[0]["confidence"],
            "top_crops": top3,
            "all_crops": all_scores,
            "input_summary": {
                "Nitrogen": n, "Phosphorus": p, "Potassium": k,
                "Temperature": temp, "Humidity": humidity,
                "pH": ph, "Rainfall": rainfall,
            }
        }
        for r in top3:
            db.save_crop_recommendation(
                r["crop"], r["confidence"], r["rank"],
                {"n": n, "p": p, "k": k, "temp": temp, "humidity": humidity, "ph": ph, "rainfall": rainfall}
            )
        return jsonify(result)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500


@app.route("/api/yield-predict", methods=["POST"])
def yield_predict():
    data = request.get_json()
    err = validate_fields(data, REQUIRED_FIELDS_YIELD)
    if err:
        return jsonify(err[0]), err[1]

    crop = data["Crop"]
    n = data["Nitrogen"]
    p = data["Phosphorus"]
    k = data["Potassium"]
    temp = data["Temperature"]
    humidity = data["Humidity"]
    ph = data["pH"]
    rainfall = data["Rainfall"]

    try:
        predicted, model_used = yield_predictor.predict(crop, n, p, k, temp, humidity, ph, rainfall)
    except Exception as e:
        return jsonify({"error": f"Yield prediction failed: {str(e)}"}), 500

    base = yield_predictor.get_base_yield(crop)
    ratio = predicted / base if base > 0 else 0
    if ratio >= 0.9:
        quality = "Excellent"
    elif ratio >= 0.75:
        quality = "Good"
    elif ratio >= 0.55:
        quality = "Average"
    else:
        quality = "Poor"

    result = {
        "crop": crop,
        "predicted_yield_tons_per_acre": predicted,
        "yield_quality": quality,
        "base_yield_tons_per_acre": base,
        "model_used": model_used,
        "input_summary": {
            "Crop": crop, "Nitrogen": n, "Phosphorus": p, "Potassium": k,
            "Temperature": temp, "Humidity": humidity, "pH": ph, "Rainfall": rainfall,
        }
    }
    db.save_yield_prediction(crop, predicted, quality, {
        "n": n, "p": p, "k": k, "temp": temp, "humidity": humidity, "ph": ph, "rainfall": rainfall
    })
    return jsonify(result)


@app.route("/api/soil-analyze", methods=["POST"])
def soil_analyze():
    data = request.get_json()
    err = validate_fields(data, REQUIRED_FIELDS_SOIL)
    if err:
        return jsonify(err[0]), err[1]

    n = data["Nitrogen"]
    p = data["Phosphorus"]
    k = data["Potassium"]
    ph = data["pH"]
    oc = data["OrganicCarbon"]
    sand = data.get("Sand", 40)
    silt = data.get("Silt", 30)
    clay = data.get("Clay", 30)

    try:
        result = soil_analyzer.analyze(n, p, k, ph, oc, sand, silt, clay)
    except Exception as e:
        return jsonify({"error": f"Soil analysis failed: {str(e)}"}), 500

    db.save_soil_report({
        "nitrogen": n, "phosphorus": p, "potassium": k,
        "ph_value": ph, "organic_carbon": oc,
        "soil_type": result["soil_type"],
        "quality_label": result["quality_label"],
        "quality_score": result["quality_score"],
        "fertility_label": result["fertility_label"],
        "overall_health": result["overall_health"],
    })
    return jsonify(result)


@app.route("/api/disease-predict", methods=["POST"])
def disease_predict():
    data = request.get_json()
    if data is None:
        return jsonify({"error": "Request body required"}), 400

    temp = data.get("Temperature", 25)
    humidity = data.get("Humidity", 65)
    rainfall = data.get("Rainfall", 100)
    crop = data.get("Crop", "Rice")

    image_bytes = None
    if "image" in data:
        try:
            image_bytes = bytes(data["image"])
        except Exception:
            pass

    try:
        result = disease_predictor.predict(temp, humidity, rainfall, crop, image_bytes)
    except Exception as e:
        return jsonify({"error": f"Disease prediction failed: {str(e)}"}), 500

    db.save_disease_report(result, crop, {
        "temp": temp, "humidity": humidity, "rainfall": rainfall
    })
    return jsonify(result)


@app.route("/api/weather-advisory", methods=["POST"])
def weather_advisory():
    data = request.get_json()
    if data is None:
        return jsonify({"error": "Request body required"}), 400

    temp = data.get("Temperature", 25)
    humidity = data.get("Humidity", 65)
    rainfall = data.get("Rainfall", 50)
    wind_speed = data.get("WindSpeed", 10)
    season = data.get("Season", "Monsoon")
    condition = data.get("Condition", "Clear")

    try:
        result = weather_advisor.analyze(temp, humidity, rainfall, wind_speed, season, condition)
    except Exception as e:
        return jsonify({"error": f"Weather advisory failed: {str(e)}"}), 500

    db.save_weather_report(result, {
        "temp": temp, "humidity": humidity, "rainfall": rainfall,
        "wind": wind_speed, "season": season, "condition": condition,
    })
    return jsonify(result)


@app.route("/api/farming-recommend", methods=["POST"])
def farming_recommend():
    data = request.get_json()
    if data is None:
        return jsonify({"error": "Request body required"}), 400

    crop = data.get("Crop", "Rice")
    n = data.get("Nitrogen", 60)
    p = data.get("Phosphorus", 45)
    k = data.get("Potassium", 35)
    temp = data.get("Temperature", 25)
    humidity = data.get("Humidity", 65)
    rainfall = data.get("Rainfall", 100)
    season = data.get("Season", "Monsoon")
    disease_detected = data.get("DiseaseDetected")
    disease_risks = data.get("DiseaseRisks")
    soil_quality = data.get("SoilQuality")
    yield_pred = data.get("YieldPrediction")

    try:
        result = farming_advisor.generate_all_recommendations(
            crop=crop, n=n, p=p, k=k,
            temp=temp, humidity=humidity, rainfall=rainfall,
            season=season, disease_detected=disease_detected,
            disease_risks=disease_risks, soil_quality=soil_quality,
            yield_prediction=yield_pred,
        )
    except Exception as e:
        return jsonify({"error": f"Failed to generate recommendations: {str(e)}"}), 500

    db.save_farming_recommendation(result)
    return jsonify(result)


@app.route("/api/risk-assess", methods=["POST"])
def risk_assess():
    data = request.get_json()
    if data is None:
        return jsonify({"error": "Request body required"}), 400

    soil = data.get("SoilAnalysis")
    weather = data.get("WeatherAnalysis")
    yield_data = data.get("YieldData", {})
    disease = data.get("DiseaseData")
    crop = data.get("Crop", "Rice")
    rainfall = data.get("Rainfall", 100)
    temp = data.get("Temperature", 25)
    season = data.get("Season", "Monsoon")
    predicted_yield = yield_data.get("predicted_yield")

    soil_risk, soil_score, soil_factors = risk_assessor.assess_soil_risk(soil)
    weather_risk, weather_score, weather_factors = risk_assessor.assess_weather_risk(weather)
    yield_risk, yield_score, yield_factors = risk_assessor.assess_yield_risk(predicted_yield, crop)
    disease_risk, disease_score, disease_factors = risk_assessor.assess_disease_risk(disease)
    water_risk, water_score, water_factors = risk_assessor.assess_water_risk(rainfall, temp, crop)
    market_risk, market_score, market_factors = risk_assessor.assess_market_risk(crop, predicted_yield, season)

    overall_level, overall_score, risk_details = risk_assessor.assess_overall_risk(
        soil_risk, weather_risk, yield_risk, disease_risk, water_risk, market_risk
    )

    result = {
        "overall_risk": {"level": overall_level, "score": overall_score},
        "details": risk_details,
        "component_risks": {
            "soil": {"level": soil_risk, "score": soil_score, "factors": soil_factors},
            "weather": {"level": weather_risk, "score": weather_score, "factors": weather_factors},
            "yield": {"level": yield_risk, "score": yield_score, "factors": yield_factors},
            "disease": {"level": disease_risk, "score": disease_score, "factors": disease_factors},
            "water": {"level": water_risk, "score": water_score, "factors": water_factors},
            "market": {"level": market_risk, "score": market_score, "factors": market_factors},
        },
    }
    db.save_risk_assessment(overall_level, overall_score, risk_details)
    return jsonify(result)


@app.route("/api/history/<table>", methods=["GET"])
def get_history(table):
    allowed = {
        "crop": "get_crop_recommendations",
        "yield": "get_yield_predictions",
        "soil": "get_soil_reports",
        "disease": "get_disease_reports",
        "weather": "get_weather_reports",
        "farming": "get_farming_recommendations",
        "risk": "get_risk_assessments",
    }
    if table not in allowed:
        return jsonify({"error": f"Invalid table. Allowed: {list(allowed.keys())}"}), 400
    limit = request.args.get("limit", 20, type=int)
    try:
        df = getattr(db, allowed[table])(limit)
        return jsonify(json.loads(df.to_json(orient="records")))
    except Exception as e:
        return jsonify({"error": f"Failed to retrieve history: {str(e)}"}), 500


@app.route("/api/farm-info", methods=["GET", "POST"])
def farm_info():
    if request.method == "GET":
        try:
            info = db.get_farm_info()
            return jsonify(info)
        except Exception as e:
            return jsonify({"error": f"Failed to get farm info: {str(e)}"}), 500
    data = request.get_json()
    if data:
        try:
            db.update_farm_info(
                name=data.get("farm_name"),
                location=data.get("location"),
                area=data.get("area_hectares"),
                soil_type=data.get("soil_type"),
            )
            return jsonify({"status": "updated"})
        except Exception as e:
            return jsonify({"error": f"Failed to update farm info: {str(e)}"}), 500
    return jsonify({"error": "No data provided"}), 400


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "crop_model_loaded": crop_predictor.loaded,
        "yield_model_loaded": yield_predictor.loaded,
        "disease_model_loaded": disease_predictor.loaded,
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("DEBUG", "False").lower() == "true"
    print(f"=== AgriVerse AI API Server ===")
    print(f"Running on: http://0.0.0.0:{port}")
    print(f"Debug mode: {debug}")
    print(f"Models loaded: crop={crop_predictor.loaded}, yield={yield_predictor.loaded}, disease={disease_predictor.loaded}")
    print(f"================================")
    app.run(host="0.0.0.0", port=port, debug=debug)
