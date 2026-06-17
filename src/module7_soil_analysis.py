import os
import json
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

NUTRIENT_RANGES = {
    "Nitrogen":    {"deficient": (0, 40),    "optimal": (40, 80),    "excessive": (80, 200)},
    "Phosphorus":  {"deficient": (0, 30),    "optimal": (30, 60),    "excessive": (60, 150)},
    "Potassium":   {"deficient": (0, 25),    "optimal": (25, 55),    "excessive": (55, 150)},
    "OrganicCarbon":{"deficient": (0, 0.5),  "optimal": (0.5, 1.5), "excessive": (1.5, 5.0)},
}

PH_RANGES = {"Acidic": (0, 6.0), "Slightly Acidic": (6.0, 6.5), "Neutral": (6.5, 7.3), "Slightly Alkaline": (7.3, 8.0), "Alkaline": (8.0, 14)}

SOIL_TEXTURE_GUIDE = {
    "Clay": "Excellent water retention, heavy to work, good nutrient holding",
    "Clay Loam": "Good balance, moderate drainage, fertile",
    "Loamy": "Ideal texture, best for most crops, good drainage and nutrients",
    "Sandy Loam": "Good drainage, easy to work, moderate fertility",
    "Sandy": "Poor water retention, low nutrients, drains quickly"
}


def load_soil_data():
    path = os.path.join(DATA_DIR, "soil_processed.csv")
    if not os.path.exists(path):
        raw_path = os.path.join(DATA_DIR, "soil_data.csv")
        if not os.path.exists(raw_path):
            print("No soil data found. Run data_collection.py first.")
            return None
        print("Processed soil data not found. Using raw soil data.")
        return pd.read_csv(raw_path)
    return pd.read_csv(path)


def classify_nutrient(value, nutrient):
    ranges = NUTRIENT_RANGES.get(nutrient)
    if not ranges:
        return "Unknown", 0
    if ranges["deficient"][0] <= value < ranges["deficient"][1]:
        return "Deficient", 0
    elif ranges["optimal"][0] <= value < ranges["optimal"][1]:
        return "Optimal", 1
    else:
        return "Excessive", 2


def classify_ph(value):
    for label, (lo, hi) in PH_RANGES.items():
        if lo <= value < hi:
            return label
    return "Unknown"


def assess_nutrient_health(value, nutrient):
    status, _ = classify_nutrient(value, nutrient)
    if status == "Optimal":
        return status, "Good", "✅ No action needed"
    elif status == "Deficient":
        if nutrient == "Nitrogen":
            return status, "Low", "🔼 Apply urea or nitrogen-rich fertilizer"
        elif nutrient == "Phosphorus":
            return status, "Low", "🔼 Add superphosphate or bone meal"
        elif nutrient == "Potassium":
            return status, "Low", "🔼 Apply potash or wood ash"
        elif nutrient == "OrganicCarbon":
            return status, "Low", "🔼 Add compost or farmyard manure"
        return status, "Low", "🔼 Consider appropriate supplementation"
    else:
        if nutrient == "Nitrogen":
            return status, "High", "🔽 Reduce nitrogen application, use low-N fertilizer"
        elif nutrient == "Phosphorus":
            return status, "High", "🔽 Avoid phosphate fertilizers temporarily"
        elif nutrient == "Potassium":
            return status, "High", "🔽 Reduce potash application"
        elif nutrient == "OrganicCarbon":
            return status, "High", "✅ Good organic matter, maintain with light composting"
        return status, "High", "🔽 Reduce application of this nutrient"


def analyze_soil_sample(row):
    analysis = {"sample_id": row.name if hasattr(row, 'name') else 0}
    nutrient_issues = 0
    total_nutrients = 0

    for nutrient in ["Nitrogen", "Phosphorus", "Potassium", "OrganicCarbon"]:
        if nutrient not in row or pd.isna(row[nutrient]):
            continue
        total_nutrients += 1
        val = row[nutrient]
        status, health, advice = assess_nutrient_health(val, nutrient)
        analysis[nutrient] = {"value": val, "status": status, "health": health, "advice": advice}
        if status != "Optimal":
            nutrient_issues += 1

    analysis["pH"] = {"value": row.get("pH", None)}
    if "pH" in row and not pd.isna(row.get("pH")):
        analysis["pH"]["category"] = classify_ph(row["pH"])
        if analysis["pH"]["category"] in ("Acidic", "Alkaline"):
            nutrient_issues += 1
            total_nutrients += 1

    analysis["soil_type"] = row.get("SoilType", row.get("TextureCategory", "Unknown"))
    analysis["texture_guide"] = SOIL_TEXTURE_GUIDE.get(analysis["soil_type"], "—")

    if "QualityScore" in row and not pd.isna(row.get("QualityScore")):
        score = row["QualityScore"]
        analysis["quality_score"] = int(score)
        if score >= 80:
            analysis["quality_label"] = "Excellent"
            analysis["quality_emoji"] = "🌟"
        elif score >= 60:
            analysis["quality_label"] = "Good"
            analysis["quality_emoji"] = "👍"
        elif score >= 40:
            analysis["quality_label"] = "Average"
            analysis["quality_emoji"] = "😐"
        elif score >= 20:
            analysis["quality_label"] = "Poor"
            analysis["quality_emoji"] = "⚠️"
        else:
            analysis["quality_label"] = "Very Poor"
            analysis["quality_emoji"] = "🚨"

    if "FertilityScore" in row and not pd.isna(row.get("FertilityScore")):
        fs = row["FertilityScore"]
        analysis["fertility_score"] = int(fs)
        if fs >= 80:
            analysis["fertility_label"] = "Very Fertile"
        elif fs >= 60:
            analysis["fertility_label"] = "Fertile"
        elif fs >= 40:
            analysis["fertility_label"] = "Moderately Fertile"
        elif fs >= 20:
            analysis["fertility_label"] = "Low Fertility"
        else:
            analysis["fertility_label"] = "Poor"

    if total_nutrients > 0:
        health_pct = (1 - nutrient_issues / total_nutrients) * 100
        analysis["health_percentage"] = round(health_pct, 1)
        if health_pct >= 80:
            analysis["overall_health"] = "Healthy"
        elif health_pct >= 50:
            analysis["overall_health"] = "Needs Attention"
        else:
            analysis["overall_health"] = "Requires Intervention"

    recommendations = generate_recommendations(analysis)
    analysis["recommendations"] = recommendations

    return analysis


def analyze_all_samples(df):
    print(f"\n--- Analyzing {len(df)} Soil Samples ---")
    all_analyses = []
    for idx, row in df.iterrows():
        analysis = analyze_soil_sample(row)
        all_analyses.append(analysis)

    summary = summarize_analyses(all_analyses)
    return all_analyses, summary


def summarize_analyses(analyses):
    summary = {"total_samples": len(analyses)}

    health_counts = {}
    quality_counts = {}
    fertility_counts = {}
    ph_categories = {}
    soil_types = {}
    recommendations_pool = []

    for a in analyses:
        oh = a.get("overall_health", "Unknown")
        health_counts[oh] = health_counts.get(oh, 0) + 1

        ql = a.get("quality_label", "Unknown")
        quality_counts[ql] = quality_counts.get(ql, 0) + 1

        fl = a.get("fertility_label", "Unknown")
        fertility_counts[fl] = fertility_counts.get(fl, 0) + 1

        pc = a.get("pH", {}).get("category", "Unknown")
        ph_categories[pc] = ph_categories.get(pc, 0) + 1

        st = a.get("soil_type", "Unknown")
        soil_types[st] = soil_types.get(st, 0) + 1

        recommendations_pool.extend(a.get("recommendations", []))

    summary["health_distribution"] = health_counts
    summary["quality_distribution"] = quality_counts
    summary["fertility_distribution"] = fertility_counts
    summary["ph_distribution"] = ph_categories
    summary["soil_type_distribution"] = soil_types

    summary["avg_health"] = round(np.mean([a.get("health_percentage", 0) for a in analyses]), 1)
    summary["avg_quality"] = round(np.mean([a.get("quality_score", 0) for a in analyses]), 1)
    summary["avg_fertility"] = round(np.mean([a.get("fertility_score", 0) for a in analyses]), 1)

    total_issues = sum(
        1 for a in analyses
        for n in ["Nitrogen", "Phosphorus", "Potassium", "OrganicCarbon"]
        if n in a and a[n].get("status") != "Optimal"
    )
    total_checks = sum(
        1 for a in analyses
        for n in ["Nitrogen", "Phosphorus", "Potassium", "OrganicCarbon"]
        if n in a
    )
    summary["nutrient_health_rate"] = round((1 - total_issues / total_checks) * 100, 1) if total_checks else 0

    from collections import Counter
    if recommendations_pool:
        top_recs = Counter(recommendations_pool).most_common(5)
        summary["top_recommendations"] = [r[0] for r in top_recs]

    return summary


def generate_recommendations(analysis):
    recs = []
    for nutrient in ["Nitrogen", "Phosphorus", "Potassium", "OrganicCarbon"]:
        if nutrient in analysis:
            advice = analysis[nutrient].get("advice", "")
            if "🔼" in advice or "🔽" in advice:
                recs.append(advice)

    ph = analysis.get("pH", {})
    ph_cat = ph.get("category", "")
    if ph_cat == "Acidic":
        recs.append("🔼 Apply lime to raise soil pH toward neutral")
    elif ph_cat == "Alkaline":
        recs.append("🔽 Add sulfur or organic matter to lower pH")

    soil = analysis.get("soil_type", "")
    if soil == "Sandy":
        recs.append("💧 Increase organic matter to improve water retention")
    elif soil == "Clay":
        recs.append("🌱 Add gypsum or compost to improve drainage")

    if analysis.get("overall_health") == "Healthy":
        recs.insert(0, "✅ Soil is healthy. Continue with regular maintenance.")
    elif analysis.get("overall_health") == "Needs Attention":
        recs.insert(0, "⚠️ Some nutrients need adjustment before planting.")
    else:
        recs.insert(0, "🚨 Significant soil issues detected. Consider remediation before cultivation.")

    return recs


def soil_classification_clustering(df):
    print("\n--- Soil Classification via Clustering ---")
    features = ["Nitrogen", "Phosphorus", "Potassium", "pH"]
    available = [f for f in features if f in df.columns]
    if "OrganicCarbon" in df.columns:
        available.append("OrganicCarbon")
    if len(available) < 2:
        print("  Insufficient features for clustering.")
        return None

    X = df[available].dropna()
    if len(X) < 10:
        print("  Too few samples for clustering.")
        return None

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    n_clusters = min(4, len(X))
    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = km.fit_predict(X_scaled)

    cluster_map = {}
    for i in range(n_clusters):
        mask = labels == i
        cluster_samples = X[mask]
        centroid = scaler.inverse_transform(km.cluster_centers_[i].reshape(1, -1))[0]
        avg_n = centroid[0] if "Nitrogen" in available else 0
        avg_p = centroid[1] if "Phosphorus" in available else 0
        avg_k = centroid[2] if "Potassium" in available else 0
        avg_ph = centroid[3] if "pH" in available else 0

        total_avg = (avg_n / 80 + avg_p / 60 + avg_k / 55) / 3 * 100 if all([avg_n, avg_p, avg_k]) else 50
        if total_avg >= 70 and 6.0 <= avg_ph <= 7.5:
            label = "High Fertility"
        elif total_avg >= 45:
            label = "Moderate Fertility"
        else:
            label = "Low Fertility"

        cluster_map[f"Cluster {i+1}"] = {
            "label": label,
            "samples": int(mask.sum()),
            "avg_nitrogen": round(avg_n, 1),
            "avg_phosphorus": round(avg_p, 1),
            "avg_potassium": round(avg_k, 1),
            "avg_ph": round(avg_ph, 1),
        }

    print(f"  Clusters formed: {n_clusters}")
    for cid, info in cluster_map.items():
        print(f"    {cid} ({info['label']}): {info['samples']} samples - "
              f"N={info['avg_nitrogen']}, P={info['avg_phosphorus']}, "
              f"K={info['avg_potassium']}, pH={info['avg_ph']}")

    return {"clusters": cluster_map, "scaler": scaler, "model": km}


def save_analysis_results(analyses, summary, clusters):
    os.makedirs(MODEL_DIR, exist_ok=True)

    report_path = os.path.join(MODEL_DIR, "soil_analysis_report.json")
    report = {"summary": summary, "cluster_info": clusters}
    if clusters and "clusters" in clusters:
        report["cluster_info"] = clusters["clusters"]
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"  Analysis report saved: {report_path}")

    model_path = os.path.join(MODEL_DIR, "soil_analysis.pkl")
    import joblib
    joblib.dump({
        "nutrient_ranges": NUTRIENT_RANGES,
        "ph_ranges": PH_RANGES,
        "texture_guide": SOIL_TEXTURE_GUIDE,
        "summary": summary,
    }, model_path)
    print(f"  Analysis model saved: {model_path}")

    csv_path = os.path.join(DATA_DIR, "soil_analysis_results.csv")
    rows = []
    for a in analyses:
        row = {
            "sample_id": a.get("sample_id", 0),
            "soil_type": a.get("soil_type", ""),
            "quality_score": a.get("quality_score", 0),
            "quality_label": a.get("quality_label", ""),
            "fertility_score": a.get("fertility_score", 0),
            "fertility_label": a.get("fertility_label", ""),
            "overall_health": a.get("overall_health", ""),
            "health_percentage": a.get("health_percentage", 0),
            "ph_category": a.get("pH", {}).get("category", ""),
        }
        for n in ["Nitrogen", "Phosphorus", "Potassium", "OrganicCarbon"]:
            if n in a:
                row[f"{n}_status"] = a[n]["status"]
        rows.append(row)
    result_df = pd.DataFrame(rows)
    result_df.to_csv(csv_path, index=False)
    print(f"  Analysis results saved: {csv_path} ({len(result_df)} rows)")


def print_analysis(analysis):
    print(f"\n{'='*55}")
    print(f"  SOIL ANALYSIS REPORT - Sample #{analysis['sample_id']}")
    print(f"{'='*55}")
    print(f"  Soil Type:   {analysis.get('soil_type', 'N/A')}")
    print(f"  Description: {analysis.get('texture_guide', 'N/A')}")

    if analysis.get("quality_label"):
        eq = analysis.get("quality_emoji", "")
        print(f"  Soil Quality: {eq} {analysis['quality_label']} ({analysis.get('quality_score', 'N/A')}/100)")
    if analysis.get("fertility_label"):
        print(f"  Fertility:   {analysis['fertility_label']} ({analysis.get('fertility_score', 'N/A')}/100)")

    ph = analysis.get("pH", {})
    if ph.get("category"):
        print(f"  pH Level:    {ph.get('value', 'N/A')} - {ph['category']}")

    print(f"\n  --- Nutrient Analysis ---")
    for nutrient in ["Nitrogen", "Phosphorus", "Potassium", "OrganicCarbon"]:
        if nutrient in analysis:
            info = analysis[nutrient]
            icon = "✅" if info["status"] == "Optimal" else "⚠️" if info["status"] == "Deficient" else "📈"
            print(f"  {icon} {nutrient:15s}: {info['value']} -> {info['status']} ({info['health']})")

    if analysis.get("overall_health"):
        h_icon = "✅" if analysis["overall_health"] == "Healthy" else "⚠️"
        print(f"\n  Overall Health: {h_icon} {analysis['overall_health']} ({analysis.get('health_percentage', 0)}%)")

    print(f"\n  --- Recommendations ---")
    for r in analysis.get("recommendations", []):
        print(f"  • {r}")


def print_summary(summary):
    print(f"\n{'='*55}")
    print(f"  SOIL ANALYSIS SUMMARY")
    print(f"{'='*55}")
    print(f"  Total Samples:           {summary['total_samples']}")
    print(f"  Avg Health Score:        {summary.get('avg_health', 'N/A')}%")
    print(f"  Avg Quality Score:       {summary.get('avg_quality', 'N/A')}/100")
    print(f"  Avg Fertility Score:     {summary.get('avg_fertility', 'N/A')}/100")
    print(f"  Nutrient Health Rate:    {summary.get('nutrient_health_rate', 'N/A')}%")

    if "health_distribution" in summary:
        print(f"\n  Health Distribution:")
        for k, v in sorted(summary["health_distribution"].items()):
            pct = v / summary['total_samples'] * 100
            print(f"    {k:25s}: {v:3d} samples ({pct:.0f}%)")

    if "quality_distribution" in summary:
        print(f"\n  Quality Distribution:")
        for k, v in sorted(summary["quality_distribution"].items()):
            pct = v / summary['total_samples'] * 100
            print(f"    {k:25s}: {v:3d} samples ({pct:.0f}%)")

    if "fertility_distribution" in summary:
        print(f"\n  Fertility Distribution:")
        for k, v in sorted(summary["fertility_distribution"].items()):
            pct = v / summary['total_samples'] * 100
            print(f"    {k:25s}: {v:3d} samples ({pct:.0f}%)")

    if "ph_distribution" in summary:
        print(f"\n  pH Distribution:")
        for k, v in sorted(summary["ph_distribution"].items()):
            pct = v / summary['total_samples'] * 100
            print(f"    {k:20s}: {v:3d} samples ({pct:.0f}%)")

    if "top_recommendations" in summary:
        print(f"\n  Top Recommendations:")
        for r in summary["top_recommendations"]:
            print(f"  • {r}")


def compute_quality_score(row):
    score = 0
    if "pH" in row and not pd.isna(row.get("pH")):
        if 6.0 <= row["pH"] <= 7.5:
            score += 20
        elif 5.5 <= row["pH"] < 6.0 or 7.5 < row["pH"] <= 8.0:
            score += 10
    if "OrganicCarbon" in row and not pd.isna(row.get("OrganicCarbon")):
        if row["OrganicCarbon"] >= 1.0:
            score += 20
        elif row["OrganicCarbon"] >= 0.5:
            score += 10
    if "Nitrogen" in row and not pd.isna(row.get("Nitrogen")):
        if 40 <= row["Nitrogen"] <= 90:
            score += 20
    if "Phosphorus" in row and not pd.isna(row.get("Phosphorus")):
        if 30 <= row["Phosphorus"] <= 70:
            score += 20
    if "Potassium" in row and not pd.isna(row.get("Potassium")):
        if 25 <= row["Potassium"] <= 60:
            score += 20
    return score


def predict_sample():
    print("\n--- Interactive Soil Analysis ---")
    print("Enter soil test values:")
    try:
        n = float(input("  Nitrogen (mg/kg): "))
        p = float(input("  Phosphorus (mg/kg): "))
        k = float(input("  Potassium (mg/kg): "))
        ph = float(input("  pH: "))
        oc = float(input("  Organic Carbon (%): "))
        sand = float(input("  Sand (%): "))
        silt = float(input("  Silt (%): "))
        clay = float(input("  Clay (%): "))

        row = pd.Series({
            "Nitrogen": n, "Phosphorus": p, "Potassium": k,
            "pH": ph, "OrganicCarbon": oc,
            "Sand": sand, "Silt": clay,
        })
        if clay >= 35:
            row["SoilType"] = "Clay"
        elif silt >= 30 and clay >= 25:
            row["SoilType"] = "Clay Loam"
        elif sand >= 55:
            row["SoilType"] = "Sandy"
        elif sand >= 45 and clay <= 25:
            row["SoilType"] = "Sandy Loam"
        else:
            row["SoilType"] = "Loamy"

        row["QualityScore"] = compute_quality_score(row)

        analysis = analyze_soil_sample(row)
        print_analysis(analysis)

    except Exception as e:
        print(f"Error: {e}")


def main():
    print("=" * 60)
    print("  AI SMART AGRICULTURE - MODULE 7: SOIL ANALYSIS ENGINE")
    print("=" * 60)

    df = load_soil_data()
    if df is None:
        print("Cannot proceed without soil data.")
        return

    print(f"  Dataset: {df.shape[0]} rows, {df.shape[1]} columns")
    print(f"  Columns: {list(df.columns)}")

    all_analyses, summary = analyze_all_samples(df)

    sample = all_analyses[0]
    print_analysis(sample)

    print_summary(summary)

    clusters = soil_classification_clustering(df)

    save_analysis_results(all_analyses, summary, clusters)

    print(f"\n{'='*55}")
    print("  MODULE 7 SUMMARY")
    print(f"{'='*55}")
    print(f"  Samples Analyzed:       {summary['total_samples']}")
    print(f"  Overall Health Rate:    {summary.get('avg_health', 'N/A')}%")
    print(f"  Avg Quality Score:      {summary.get('avg_quality', 'N/A')}/100")
    print(f"  Avg Fertility Score:    {summary.get('avg_fertility', 'N/A')}/100")
    print(f"  Nutrient Health Rate:   {summary.get('nutrient_health_rate', 'N/A')}%")
    print(f"  Soil Clusters:          {len(clusters['clusters']) if clusters else 0}")
    print(f"  Reports saved:          models/soil_analysis_report.json, models/soil_analysis.pkl")
    print(f"  Results saved:          data/soil_analysis_results.csv")
    print("  Module 7 - Soil Analysis Engine: COMPLETE")


def analyze_single(n, p, k, ph, oc, soil_type):
    row = pd.Series({
        "Nitrogen": n, "Phosphorus": p, "Potassium": k,
        "pH": ph, "OrganicCarbon": oc, "SoilType": soil_type
    })
    return analyze_soil_sample(row)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "predict":
        predict_sample()
    else:
        main()
