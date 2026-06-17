# AI Smart Agriculture Advisory System - API Documentation

## Base URL
```
http://localhost:5000
```

---

## 1. Crop Recommendation API

### POST /api/crop-recommend
Recommends suitable crops based on soil and environmental conditions.

**Request Body:**
```json
{
    "Nitrogen": 60,
    "Phosphorus": 45,
    "Potassium": 35,
    "Temperature": 25.0,
    "Humidity": 70,
    "pH": 6.5,
    "Rainfall": 150
}
```

**Response:**
```json
{
    "recommended_crop": "Rice",
    "confidence": 95.0,
    "top_crops": [
        {"rank": 1, "crop": "Rice", "confidence": 95.0},
        {"rank": 2, "crop": "Maize", "confidence": 88.0},
        {"rank": 3, "crop": "Wheat", "confidence": 84.0}
    ],
    "all_crops": [{"Crop": "Rice", "Confidence": "95.0%"}, ...],
    "input_summary": { ... }
}
```

---

## 2. Yield Prediction API

### POST /api/yield-predict
Predicts expected crop yield in tons per acre.

**Request Body:**
```json
{
    "Crop": "Rice",
    "Nitrogen": 60,
    "Phosphorus": 45,
    "Potassium": 35,
    "Temperature": 25.0,
    "Humidity": 70,
    "pH": 6.5,
    "Rainfall": 150
}
```

**Response:**
```json
{
    "crop": "Rice",
    "predicted_yield_tons_per_acre": 5.2,
    "yield_quality": "Excellent",
    "base_yield_tons_per_acre": 4.5,
    "model_used": "ml_model",
    "input_summary": { ... }
}
```

---

## 3. Soil Analysis API

### POST /api/soil-analyze
Analyzes soil quality and nutrient levels.

**Request Body:**
```json
{
    "Nitrogen": 60,
    "Phosphorus": 45,
    "Potassium": 35,
    "pH": 6.5,
    "OrganicCarbon": 1.0,
    "Sand": 40,
    "Silt": 30,
    "Clay": 30
}
```

**Response:**
```json
{
    "soil_type": "Loam",
    "quality_label": "Good",
    "quality_score": 75,
    "fertility_label": "Moderate",
    "overall_health": "Healthy",
    "health_percentage": 82,
    "ph_value": 6.5,
    "ph_category": "Neutral",
    "nutrients": {
        "Nitrogen": {"value": 60, "status": "Optimal", "range": "40-80"},
        "Phosphorus": {"value": 45, "status": "Optimal", "range": "30-60"},
        "Potassium": {"value": 35, "status": "Optimal", "range": "25-55"},
        "Organic Carbon": {"value": 1.0, "status": "Optimal", "range": "0.5-1.5"}
    },
    "recommendations": [...],
    "suitable_crops": [...]
}
```

---

## 4. Disease Detection API

### POST /api/disease-predict
Detects crop diseases using environmental conditions and optional leaf image.

**Request Body:**
```json
{
    "Temperature": 25.0,
    "Humidity": 70,
    "Rainfall": 100,
    "Crop": "Rice"
}
```

**Response:**
```json
{
    "disease_detected": "Leaf Blight",
    "confidence": 92,
    "risk_level": "Moderate",
    "description": "...",
    "symptoms": [...],
    "treatment": [...],
    "prevention": [...],
    "crops_affected": [...],
    "all_disease_scores": [...],
    "environment": {"temperature": 25.0, "humidity": 70, "rainfall": 100},
    "image_analysis": null
}
```

---

## 5. Weather Advisory API

### POST /api/weather-advisory
Provides weather-based farming recommendations.

**Request Body:**
```json
{
    "Temperature": 25.0,
    "Humidity": 65,
    "Rainfall": 50,
    "WindSpeed": 10.0,
    "Season": "Monsoon",
    "Condition": "Clear"
}
```

**Response:**
```json
{
    "temperature": {"value": 25, "category": "Moderate"},
    "humidity": {"value": 65, "category": "Moderate"},
    "rainfall": {"value": 50, "category": "Moderate"},
    "wind_speed": {"value": 10, "category": "Moderate"},
    "risk_level": "Low",
    "risk_score": 3,
    "advisory": "Proceed with sowing.",
    "risk_factors": [...],
    "disease_risks": [...],
    "recommendations": [...],
    "season": "Monsoon",
    "suitable_crops": [...],
    "season_activity": "..."
}
```

---

## 6. Farming Recommendation API

### POST /api/farming-recommend
Generates actionable farming recommendations.

**Request Body:**
```json
{
    "Crop": "Rice",
    "Nitrogen": 60,
    "Phosphorus": 45,
    "Potassium": 35,
    "Temperature": 25.0,
    "Humidity": 65,
    "Rainfall": 100,
    "Season": "Monsoon"
}
```

**Response:**
```json
{
    "fertilizer_advice": {...},
    "irrigation_advice": {...},
    "pest_management": {...},
    "crop_rotation_advice": {...},
    "harvest_planning": {...},
    "priority_actions": [...]
}
```

---

## 7. Risk Assessment API

### POST /api/risk-assess
Assesses farming risks across multiple dimensions.

**Request Body:**
```json
{
    "SoilAnalysis": {...},
    "WeatherAnalysis": {...},
    "YieldData": {"predicted_yield": 5.2},
    "DiseaseData": {...},
    "Crop": "Rice",
    "Rainfall": 100,
    "Temperature": 25,
    "Season": "Monsoon"
}
```

**Response:**
```json
{
    "overall_risk": {"level": "Medium", "score": 45},
    "details": [...],
    "component_risks": {
        "soil": {"level": "Low", "score": 20, "factors": [...]},
        "weather": {"level": "Low", "score": 30, "factors": [...]},
        "yield": {"level": "Low", "score": 15, "factors": [...]},
        "disease": {"level": "Moderate", "score": 55, "factors": [...]},
        "water": {"level": "Low", "score": 25, "factors": [...]},
        "market": {"level": "Medium", "score": 50, "factors": [...]}
    }
}
```

---

## 8. Utility Endpoints

### GET /api/health
Health status of all loaded models.

### GET /api/weather/current?city=Mumbai
Fetch live weather data from OpenWeatherMap API.

### GET /api/history/{table}
Retrieve historical data. Tables: crop, yield, soil, disease, weather, farming, risk.

### GET/POST /api/farm-info
Retrieve or update farm profile information.

---

## Running the Server

```bash
# Default (port 5000)
python api_app.py

# Custom port
set PORT=8080 && python api_app.py

# Using launcher
python run_api.py

# Debug mode
set DEBUG=True && python run_api.py
```

## Testing with curl

```bash
curl -X POST http://localhost:5000/api/crop-recommend \
  -H "Content-Type: application/json" \
  -d '{"Nitrogen":60,"Phosphorus":45,"Potassium":35,"Temperature":25,"Humidity":70,"pH":6.5,"Rainfall":150}'
```
