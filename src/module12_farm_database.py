import os
import sys
import pandas as pd
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def run():
    print("=" * 60)
    print("Module 12: Database & Farm Storage System")
    print("=" * 60)

    os.makedirs(DATA_DIR, exist_ok=True)

    from utils.farm_database import FarmDatabase

    db = FarmDatabase()

    print("\n[1/6] Initializing database...")
    summary = db.get_all_tables_summary()
    for table, count in summary.items():
        print(f"    {table}: {count} records")
    print("    Database path:", db.db_path)

    print("\n[2/6] Storing sample soil reports...")
    soil_samples = [
        {"n": 65, "p": 42, "k": 38, "ph_value": 6.8, "oc": 1.2,
         "soil_type": "Loamy", "quality_label": "Good", "quality_score": 78,
         "fertility_label": "Moderately Fertile", "health_label": "Healthy"},
        {"n": 35, "p": 25, "k": 20, "ph_value": 5.5, "oc": 0.6,
         "soil_type": "Sandy", "quality_label": "Average", "quality_score": 45,
         "fertility_label": "Low Fertility", "health_label": "Needs Improvement"},
    ]
    for sample in soil_samples:
        sid = db.save_soil_report(sample)
        print(f"    Saved soil report #{sid} - {sample['soil_type']} soil (score: {sample['quality_score']})")

    print("\n[3/6] Storing sample crop recommendations...")
    recs = [("Rice", 95, 1), ("Wheat", 88, 2), ("Maize", 82, 3)]
    inputs = {"n": 60, "p": 45, "k": 35, "temp": 25, "humidity": 70, "ph": 6.5, "rainfall": 150}
    for crop, conf, rank in recs:
        rid = db.save_crop_recommendation(crop, conf, rank, inputs)
        print(f"    Saved recommendation #{rid} - {crop} ({conf}%)")

    print("\n[4/6] Storing sample yield predictions...")
    yields = [("Rice", 5.2, "Excellent"), ("Wheat", 4.1, "Good"), ("Maize", 3.5, "Average")]
    for crop, y, q in yields:
        yid = db.save_yield_prediction(crop, y, q, inputs)
        print(f"    Saved yield prediction #{yid} - {crop}: {y} tons/acre ({q})")

    print("\n[5/6] Storing sample disease reports...")
    dis_data = {"disease_detected": "Leaf Blight", "confidence": 87, "risk_level": "High"}
    dis_inputs = {"temp": 28, "humidity": 85, "rainfall": 120}
    did = db.save_disease_report(dis_data, "Rice", dis_inputs)
    print(f"    Saved disease report #{did} - Leaf Blight detected on Rice")

    print("\n[6/6] Summary of all stored data...")
    summary = db.get_all_tables_summary()
    total = sum(summary.values())
    for table, count in summary.items():
        icons = {"soil_reports": "[SOIL]", "crop_recommendations": "[CROP]", "yield_predictions": "[YIELD]",
                 "disease_reports": "[DISEASE]", "weather_reports": "[WEATHER]",
                 "farming_recommendations": "[ADVISOR]", "risk_assessments": "[RISK]"}
        print(f"    {icons.get(table, '[DATA]')} {table}: {count} records")
    print(f"\n    Total records stored: {total}")

    print("\n" + "=" * 60)
    print("Module 12 completed successfully!")
    print("=" * 60)

    db.close()


if __name__ == "__main__":
    run()
