import os
import sys
import json
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")


def run():
    print("=" * 60)
    print("Module 11: Enhanced Risk Assessment System")
    print("=" * 60)

    os.makedirs(MODEL_DIR, exist_ok=True)

    from utils.risk_assessment import RiskAssessor

    assessor = RiskAssessor()

    print("\n[1/4] Testing soil risk assessment...")
    soil_samples = [
        {"quality_score": 75, "health_percentage": 80, "nutrients": {"N": {"status": "Optimal"}, "P": {"status": "Optimal"}, "K": {"status": "Optimal"}, "OC": {"status": "Optimal"}}},
        {"quality_score": 45, "health_percentage": 60, "nutrients": {"N": {"status": "Deficient"}, "P": {"status": "Optimal"}, "K": {"status": "Deficient"}, "OC": {"status": "Optimal"}}},
        {"quality_score": 25, "health_percentage": 35, "nutrients": {"N": {"status": "Deficient"}, "P": {"status": "Deficient"}, "K": {"status": "Deficient"}, "OC": {"status": "Deficient"}}},
    ]
    for i, sample in enumerate(soil_samples):
        level, score, factors = assessor.assess_soil_risk(sample)
        print(f"    Sample {i+1}: {level} (score: {score}) - {factors[0] if factors else 'No factors'}")

    print("\n[2/4] Testing disease risk assessment...")
    disease_cases = [
        {"disease_detected": "Healthy", "risk_level": "Low", "confidence": 95},
        {"disease_detected": "Powdery Mildew", "risk_level": "Moderate", "confidence": 65},
        {"disease_detected": "Leaf Blight", "risk_level": "High", "confidence": 88},
    ]
    for case in disease_cases:
        level, score, factors = assessor.assess_disease_risk(case)
        print(f"    {case['disease_detected']}: {level} (score: {score})")

    print("\n[3/4] Testing water and market risk...")
    water_tests = [("Rice", 800, 32), ("Wheat", 300, 28), ("Sugarcane", 1500, 25)]
    for crop, rain, temp in water_tests:
        level, score, factors = assessor.assess_water_risk(rain, temp, crop)
        print(f"    Water risk for {crop} (rain={rain}mm): {level} (score: {score})")

    market_tests = [("Rice", 5.2, "Monsoon"), ("Cotton", 2.0, "Summer"), ("Wheat", 4.0, "Rabi")]
    for crop, yield_val, season in market_tests:
        level, score, factors = assessor.assess_market_risk(crop, yield_val, season)
        print(f"    Market risk for {crop} (yield={yield_val}): {level} (score: {score})")

    print("\n[4/4] Testing comprehensive overall risk...")
    scenarios = [
        {"soil": "Low", "weather": "Low", "yield": "Low", "disease": "Low", "water": "Low", "market": "Low"},
        {"soil": "Moderate", "weather": "Low", "yield": "Low", "disease": "Low", "water": "Moderate", "market": "Low"},
        {"soil": "High", "weather": "Moderate", "yield": "Moderate", "disease": "High", "water": "High", "market": "Moderate"},
    ]
    for i, scenario in enumerate(scenarios):
        level, score, details = assessor.assess_overall_risk(
            scenario["soil"], scenario["weather"], scenario["yield"],
            scenario["disease"], scenario["water"], scenario["market"]
        )
        print(f"    Scenario {i+1}: {level} (score: {score}/100) - {len(details)} risk categories")

    report = {
        "generated_at": datetime.now().isoformat(),
        "risk_categories": ["Soil", "Weather", "Yield", "Disease", "Water", "Market"],
        "assessment_methods": {
            "soil": "Quality score + nutrient deficiency analysis",
            "weather": "Temperature, rainfall, wind, condition analysis",
            "yield": "Predicted vs baseline yield ratio",
            "disease": "Disease type, severity, confidence assessment",
            "water": "Rainfall vs crop water requirement comparison",
            "market": "Price volatility, demand, yield impact analysis",
        },
        "test_scenarios": len(scenarios),
        "status": "enhanced",
    }

    report_path = os.path.join(MODEL_DIR, "risk_assessment_report.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"\n    Report saved: {report_path}")

    print("\n" + "=" * 60)
    print("Module 11 completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    run()
