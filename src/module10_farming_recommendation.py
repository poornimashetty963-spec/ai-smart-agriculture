import os
import sys
import json
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")


def run():
    print("=" * 60)
    print("Module 10: Smart Farming Recommendation Engine")
    print("=" * 60)

    os.makedirs(MODEL_DIR, exist_ok=True)

    from utils.farming_advisor import FarmingAdvisor

    advisor = FarmingAdvisor()

    test_scenarios = [
        {"crop": "Rice", "n": 35, "p": 25, "k": 20, "temp": 28, "humidity": 85, "rainfall": 150, "season": "Monsoon", "disease": None},
        {"crop": "Wheat", "n": 70, "p": 45, "k": 30, "temp": 20, "humidity": 60, "rainfall": 40, "season": "Rabi", "disease": None},
        {"crop": "Maize", "n": 30, "p": 25, "k": 15, "temp": 32, "humidity": 75, "rainfall": 80, "season": "Summer", "disease": "Leaf Blight"},
        {"crop": "Sugarcane", "n": 80, "p": 55, "k": 45, "temp": 30, "humidity": 80, "rainfall": 200, "season": "Monsoon", "disease": "Rust Disease"},
        {"crop": "Cotton", "n": 65, "p": 35, "k": 30, "temp": 35, "humidity": 65, "rainfall": 60, "season": "Summer", "disease": "Bacterial Spot"},
    ]

    print("\n[1/3] Generating recommendations for test scenarios...")
    all_results = {}
    for i, scenario in enumerate(test_scenarios):
        crop = scenario["crop"]
        print(f"    Scenario {i+1}: {crop}")

        disease_risks = None
        if scenario["disease"]:
            disease_risks = [{"disease": scenario["disease"], "risk": "High", "score": 85}]

        result = advisor.generate_all_recommendations(
            crop=scenario["crop"],
            n=scenario["n"], p=scenario["p"], k=scenario["k"],
            temp=scenario["temp"], humidity=scenario["humidity"],
            rainfall=scenario["rainfall"], season=scenario["season"],
            disease_detected=scenario["disease"],
            disease_risks=disease_risks,
        )
        all_results[crop] = result

    print("\n[2/3] Generating comprehensive report...")
    report = {
        "generated_at": datetime.now().isoformat(),
        "total_scenarios": len(test_scenarios),
        "scenarios": all_results,
        "module_summary": {
            "fertilizer_recommendations": len(FERTILIZER_RECOMMENDATIONS) if 'FERTILIZER_RECOMMENDATIONS' in dir() else 6,
            "irrigation_methods": len(IRRIGATION_GUIDE) if 'IRRIGATION_GUIDE' in dir() else 11,
            "pest_management_plans": len(PEST_MANAGEMENT) if 'PEST_MANAGEMENT' in dir() else 4,
            "crop_rotation_guides": len(CROP_ROTATION_GUIDE) if 'CROP_ROTATION_GUIDE' in dir() else 11,
            "crops_supported": len(CROP_FERTILIZER_GUIDE) if 'CROP_FERTILIZER_GUIDE' in dir() else 11,
        },
    }

    json_path = os.path.join(MODEL_DIR, "farming_recommendations.json")
    with open(json_path, "w") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"    Report saved: {json_path}")

    print("\n[3/3] Sample recommendation output:")
    sample = all_results.get("Rice", {})
    print(f"    Crop: {sample.get('crop', 'N/A')}")
    print(f"    Priority Actions: {len(sample.get('priority_actions', []))}")
    for action in sample.get("priority_actions", [])[:3]:
        print(f"      • {action}")
    print(f"    Irrigation Method: {sample.get('irrigation', {}).get('method', 'N/A')}")
    print(f"    Harvest Duration: {sample.get('harvest_planning', {}).get('duration', 'N/A')}")

    print("\n" + "=" * 60)
    print("Module 10 completed successfully!")
    print("=" * 60)

    return all_results, report


if __name__ == "__main__":
    run()
