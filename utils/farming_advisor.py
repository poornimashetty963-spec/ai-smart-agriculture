import json
import os
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

FERTILIZER_RECOMMENDATIONS = {
    "Nitrogen_Deficient": {
        "fertilizer": "Urea (46-0-0)",
        "rate": "120-150 kg/ha",
        "timing": "Apply in 2-3 split doses during growing season",
        "alternatives": ["Ammonium Sulfate", "Calcium Ammonium Nitrate", "Farmyard Manure"],
    },
    "Nitrogen_Optimal": {
        "fertilizer": "Urea (46-0-0)",
        "rate": "60-80 kg/ha (maintenance dose)",
        "timing": "Apply as top dressing during vegetative growth",
        "alternatives": ["Compost tea", "Vermicompost"],
    },
    "Phosphorus_Deficient": {
        "fertilizer": "Single Super Phosphate (16% P2O5)",
        "rate": "60-80 kg P2O5/ha",
        "timing": "Apply as basal dose before sowing",
        "alternatives": ["Rock Phosphate", "Diammonium Phosphate (DAP)", "Bone Meal"],
    },
    "Phosphorus_Optimal": {
        "fertilizer": "Single Super Phosphate",
        "rate": "30-40 kg P2O5/ha",
        "timing": "Apply as basal dose",
        "alternatives": ["Compost", "Green manure"],
    },
    "Potassium_Deficient": {
        "fertilizer": "Muriate of Potash (KCl, 60% K2O)",
        "rate": "40-60 kg K2O/ha",
        "timing": "Apply as basal or in two splits",
        "alternatives": ["Potassium Sulfate", "Wood Ash", "Banana peel compost"],
    },
    "Potassium_Optimal": {
        "fertilizer": "Muriate of Potash",
        "rate": "20-30 kg K2O/ha (maintenance)",
        "timing": "Apply during land preparation",
        "alternatives": ["Compost", "Crop residue incorporation"],
    },
}

CROP_FERTILIZER_GUIDE = {
    "Rice": {"N": 120, "P": 60, "K": 40, "notes": "Split N into 3 doses: basal, tillering, panicle initiation"},
    "Wheat": {"N": 100, "P": 50, "K": 30, "notes": "Apply full P & K as basal; N in 2 splits"},
    "Maize": {"N": 140, "P": 60, "K": 50, "notes": "Apply N in 3 splits; P & K as basal"},
    "Sugarcane": {"N": 250, "P": 80, "K": 100, "notes": "Heavy feeder; apply N in 3-4 splits"},
    "Cotton": {"N": 100, "P": 50, "K": 50, "notes": "Apply N in 2-3 splits; avoid excess N"},
    "Gram": {"N": 30, "P": 60, "K": 30, "notes": "Legume; fixates N; no N fertilizer needed"},
    "Barley": {"N": 80, "P": 40, "K": 25, "notes": "Apply P & K as basal; N in 2 splits"},
    "Groundnut": {"N": 20, "P": 60, "K": 40, "notes": "Legume; minimal N; high P requirement"},
    "Soybean": {"N": 30, "P": 50, "K": 40, "notes": "Legume; inoculate with Rhizobium"},
    "Turmeric": {"N": 150, "P": 75, "K": 100, "notes": "Heavy feeder; apply well-decomposed FYM"},
    "Mustard": {"N": 80, "P": 40, "K": 30, "notes": "Apply P & K as basal; N in 2 splits"},
}

IRRIGATION_GUIDE = {
    "Rice": {"method": "Flood irrigation / Puddle", "frequency": "Continuous flooding (5-7 cm standing water)", "critical_stages": "Tillering, Panicle initiation, Flowering"},
    "Wheat": {"method": "Sprinkler / Furrow", "frequency": "5-6 irrigations per season", "critical_stages": "Crown root initiation, Tillering, Grain filling"},
    "Maize": {"method": "Furrow / Drip", "frequency": "Every 7-10 days", "critical_stages": "Silking, Tasseling, Grain filling"},
    "Sugarcane": {"method": "Furrow / Drip", "frequency": "Every 7-10 days; 25-30 irrigations", "critical_stages": "Germination, Tillering, Grand growth"},
    "Cotton": {"method": "Drip / Furrow", "frequency": "Every 10-15 days", "critical_stages": "Flowering, Boll development"},
    "Gram": {"method": "Sprinkler / Check basin", "frequency": "2-3 irrigations", "critical_stages": "Flowering, Pod filling"},
    "Barley": {"method": "Sprinkler", "frequency": "2-3 irrigations", "critical_stages": "Tillering, Grain filling"},
    "Groundnut": {"method": "Furrow / Sprinkler", "frequency": "Every 7-10 days", "critical_stages": "Flowering, Pegging, Pod filling"},
    "Soybean": {"method": "Furrow / Sprinkler", "frequency": "3-4 irrigations", "critical_stages": "Flowering, Pod filling"},
    "Turmeric": {"method": "Drip / Furrow", "frequency": "Every 5-7 days", "critical_stages": "Rhizome initiation, Sprouting"},
    "Mustard": {"method": "Sprinkler / Furrow", "frequency": "2-3 irrigations", "critical_stages": "Flowering, Silique filling"},
}

PEST_MANAGEMENT = {
    "Leaf Blight": {
        "pests": ["Brown spot fungus", "Helminthosporium oryzae"],
        "biological": ["Trichoderma viride", "Pseudomonas fluorescens"],
        "chemical": ["Mancozeb 75% WP @ 2.5 g/L", "Carbendazim 50% WP @ 1 g/L"],
        "cultural": "Remove crop debris; avoid dense planting; ensure good drainage",
    },
    "Rust Disease": {
        "pests": ["Puccinia fungus species"],
        "biological": ["Bacillus subtilis", "Trichoderma harzianum"],
        "chemical": ["Propiconazole 25% EC @ 1 ml/L", "Tebuconazole 50% EW @ 1 ml/L"],
        "cultural": "Use resistant varieties; avoid excess nitrogen; crop rotation with non-host crops",
    },
    "Powdery Mildew": {
        "pests": ["Erysiphe species", "Sphaerotheca species"],
        "biological": ["Neem oil 2%", "Sulfur 80% WP"],
        "chemical": ["Dinocap 48% EC @ 0.5 ml/L", "Hexaconazole 5% EC @ 2 ml/L"],
        "cultural": "Maintain proper spacing; avoid overhead irrigation; prune affected parts",
    },
    "Bacterial Spot": {
        "pests": ["Xanthomonas campestris", "Pseudomonas syringae"],
        "biological": ["Copper oxychloride 50% WP", "Streptomycin sulfate"],
        "chemical": ["Copper hydroxide 77% WP @ 2 g/L", "Kasugamycin 5% SL @ 2 ml/L"],
        "cultural": "Use certified disease-free seeds; avoid working in wet fields; 3-year crop rotation",
    },
}

CROP_ROTATION_GUIDE = {
    "Rice": {"good_predecessors": ["Legumes", "Maize", "Green manure"], "avoid_after": ["Rice", "Sugarcane"], "rest_period": "1 season"},
    "Wheat": {"good_predecessors": ["Rice", "Cotton", "Legumes"], "avoid_after": ["Wheat", "Barley"], "rest_period": "1 season"},
    "Maize": {"good_predecessors": ["Legumes", "Wheat", "Root crops"], "avoid_after": ["Maize", "Sorghum"], "rest_period": "1 season"},
    "Sugarcane": {"good_predecessors": ["Rice", "Legumes", "Green manure"], "avoid_after": ["Sugarcane", "Maize"], "rest_period": "2 seasons"},
    "Cotton": {"good_predecessors": ["Legumes", "Wheat", "Maize"], "avoid_after": ["Cotton", "Okra"], "rest_period": "1 season"},
    "Gram": {"good_predecessors": ["Wheat", "Mustard", "Maize"], "avoid_after": ["Gram", "Other pulses"], "rest_period": "1 season"},
    "Barley": {"good_predecessors": ["Rice", "Cotton", "Legumes"], "avoid_after": ["Wheat", "Barley"], "rest_period": "1 season"},
    "Groundnut": {"good_predecessors": ["Maize", "Cotton", "Rice"], "avoid_after": ["Groundnut", "Other legumes"], "rest_period": "2 seasons"},
    "Soybean": {"good_predecessors": ["Wheat", "Maize", "Cotton"], "avoid_after": ["Soybean", "Other legumes"], "rest_period": "1 season"},
    "Turmeric": {"good_predecessors": ["Rice", "Legumes", "Vegetables"], "avoid_after": ["Turmeric", "Ginger"], "rest_period": "2 seasons"},
    "Mustard": {"good_predecessors": ["Rice", "Wheat", "Legumes"], "avoid_after": ["Mustard", "Cabbage"], "rest_period": "1 season"},
}

SEASONAL_TIPS = {
    "Rabi": "Focus on irrigation management; protect from frost; prepare for March-April harvest",
    "Summer": "Ensure adequate irrigation; use mulch to retain moisture; monitor pest populations",
    "Monsoon": "Ensure proper drainage; prepare for paddy transplantation; watch for fungal diseases",
    "Autumn": "Harvest Kharif crops; prepare fields for Rabi sowing; soil testing recommended",
}


class FarmingAdvisor:
    def __init__(self):
        self.loaded = False
        self._load_data()

    def _load_data(self):
        json_path = os.path.join(MODEL_DIR, "farming_recommendations.json")
        if os.path.exists(json_path):
            try:
                with open(json_path, "r") as f:
                    self.data = json.load(f)
                self.loaded = True
            except:
                self.data = None
        else:
            self.data = None

    @staticmethod
    def get_fertilizer_advice(n, p, k, crop="Rice"):
        crop_guide = CROP_FERTILIZER_GUIDE.get(crop, CROP_FERTILIZER_GUIDE["Rice"])
        recommendations = []

        n_status = "Deficient" if n < 40 else "Optimal"
        p_status = "Deficient" if p < 30 else "Optimal"
        k_status = "Deficient" if k < 25 else "Optimal"

        if n_status == "Deficient":
            rec = FERTILIZER_RECOMMENDATIONS["Nitrogen_Deficient"]
            recommendations.append({
                "nutrient": "Nitrogen",
                "status": n_status,
                "current": n,
                "optimal": crop_guide["N"],
                "fertilizer": rec["fertilizer"],
                "rate": rec["rate"],
                "timing": rec["timing"],
                "alternatives": rec["alternatives"],
            })
        else:
            rec = FERTILIZER_RECOMMENDATIONS["Nitrogen_Optimal"]
            recommendations.append({
                "nutrient": "Nitrogen",
                "status": n_status,
                "current": n,
                "optimal": crop_guide["N"],
                "fertilizer": rec["fertilizer"],
                "rate": rec["rate"],
                "timing": rec["timing"],
                "alternatives": rec["alternatives"],
            })

        if p_status == "Deficient":
            rec = FERTILIZER_RECOMMENDATIONS["Phosphorus_Deficient"]
            recommendations.append({
                "nutrient": "Phosphorus",
                "status": p_status,
                "current": p,
                "optimal": crop_guide["P"],
                "fertilizer": rec["fertilizer"],
                "rate": rec["rate"],
                "timing": rec["timing"],
                "alternatives": rec["alternatives"],
            })
        else:
            rec = FERTILIZER_RECOMMENDATIONS["Phosphorus_Optimal"]
            recommendations.append({
                "nutrient": "Phosphorus",
                "status": p_status,
                "current": p,
                "optimal": crop_guide["P"],
                "fertilizer": rec["fertilizer"],
                "rate": rec["rate"],
                "timing": rec["timing"],
                "alternatives": rec["alternatives"],
            })

        if k_status == "Deficient":
            rec = FERTILIZER_RECOMMENDATIONS["Potassium_Deficient"]
            recommendations.append({
                "nutrient": "Potassium",
                "status": k_status,
                "current": k,
                "optimal": crop_guide["K"],
                "fertilizer": rec["fertilizer"],
                "rate": rec["rate"],
                "timing": rec["timing"],
                "alternatives": rec["alternatives"],
            })
        else:
            rec = FERTILIZER_RECOMMENDATIONS["Potassium_Optimal"]
            recommendations.append({
                "nutrient": "Potassium",
                "status": k_status,
                "current": k,
                "optimal": crop_guide["K"],
                "fertilizer": rec["fertilizer"],
                "rate": rec["rate"],
                "timing": rec["timing"],
                "alternatives": rec["alternatives"],
            })

        return {
            "recommendations": recommendations,
            "notes": crop_guide["notes"],
            "crop": crop,
        }

    @staticmethod
    def get_irrigation_advice(crop="Rice", rainfall=50, temp=25):
        guide = IRRIGATION_GUIDE.get(crop, IRRIGATION_GUIDE["Rice"])

        if rainfall > 100:
            adjustment = "Reduce irrigation frequency due to sufficient rainfall"
            frequency_adjusted = f"{guide['frequency']} (reduce if rainfall continues)"
        elif rainfall < 30 and temp > 30:
            adjustment = "Increase irrigation frequency due to low rainfall and high temperature"
            frequency_adjusted = f"{guide['frequency']} (increase frequency)"
        else:
            adjustment = "Standard irrigation schedule recommended"
            frequency_adjusted = guide["frequency"]

        return {
            "method": guide["method"],
            "frequency": frequency_adjusted,
            "critical_stages": guide["critical_stages"],
            "adjustment": adjustment,
            "crop": crop,
        }

    @staticmethod
    def get_pest_management(disease_detected=None, disease_risks=None):
        if disease_detected and disease_detected != "Healthy" and disease_detected in PEST_MANAGEMENT:
            info = PEST_MANAGEMENT[disease_detected]
            return {
                "disease": disease_detected,
                "pests": info["pests"],
                "biological": info["biological"],
                "chemical": info["chemical"],
                "cultural": info["cultural"],
                "source": "disease_detected",
            }

        if disease_risks:
            high_risks = [r for r in disease_risks if r.get("risk") == "High"]
            if high_risks:
                top = high_risks[0]
                disease_name = top.get("disease")
                if disease_name in PEST_MANAGEMENT:
                    info = PEST_MANAGEMENT[disease_name]
                    return {
                        "disease": disease_name,
                        "pests": info["pests"],
                        "biological": info["biological"],
                        "chemical": info["chemical"],
                        "cultural": info["cultural"],
                        "source": "environmental_risk",
                    }

        return {
            "disease": "No specific pest risk detected",
            "pests": ["Monitor fields regularly for early pest signs"],
            "biological": ["Apply neem oil as preventive measure", "Introduce beneficial insects like ladybugs"],
            "chemical": ["Use only if pest population exceeds economic threshold"],
            "cultural": "Maintain field hygiene; remove crop debris; practice crop rotation",
            "source": "preventive",
        }

    @staticmethod
    def get_crop_rotation(crop="Rice"):
        guide = CROP_ROTATION_GUIDE.get(crop, CROP_ROTATION_GUIDE["Rice"])
        return guide

    @staticmethod
    def get_harvest_planning(crop="Rice", season="Monsoon"):
        harvest_info = {
            "Rice": {"duration": "120-150 days", "harvest_window": "When grains turn golden brown", "moisture": "20-22%", "method": "Combine harvester or manual harvesting", "storage": "Dry to 14% moisture before storage"},
            "Wheat": {"duration": "100-130 days", "harvest_window": "When stalks turn golden and grains harden", "moisture": "14-16%", "method": "Combine harvester", "storage": "Dry to 12% moisture before storage"},
            "Maize": {"duration": "90-120 days", "harvest_window": "When husk turns brown and kernels dent", "moisture": "25-30%", "method": "Hand picking or mechanical picker", "storage": "Dry to 15% moisture before storage"},
            "Sugarcane": {"duration": "10-14 months", "harvest_window": "When juice brix reaches 18-20%", "moisture": "N/A", "method": "Manual cutting or mechanical harvester", "storage": "Process within 24-48 hours of harvest"},
            "Cotton": {"duration": "150-180 days", "harvest_window": "When bolls burst open fully", "moisture": "N/A", "method": "Hand picking or mechanical picker", "storage": "Store in dry, ventilated area"},
            "Gram": {"duration": "90-110 days", "harvest_window": "When pods turn brown and plants dry", "moisture": "12-14%", "method": "Manual harvesting", "storage": "Dry to 10% moisture"},
            "Barley": {"duration": "90-120 days", "harvest_window": "When stalks turn yellow and grains harden", "moisture": "14-16%", "method": "Combine harvester", "storage": "Dry to 12% moisture"},
            "Groundnut": {"duration": "100-130 days", "harvest_window": "When leaves yellow and pods have network pattern", "moisture": "N/A", "method": "Manual pulling or digger", "storage": "Dry pods to 9% moisture"},
            "Soybean": {"duration": "90-120 days", "harvest_window": "When leaves drop and pods rattle", "moisture": "14-16%", "method": "Combine harvester", "storage": "Dry to 12% moisture"},
            "Turmeric": {"duration": "8-10 months", "harvest_window": "When leaves turn yellow and dry", "moisture": "N/A", "method": "Manual digging", "storage": "Cure and dry rhizomes"},
            "Mustard": {"duration": "100-130 days", "harvest_window": "When pods turn brown and seeds rattle", "moisture": "10-12%", "method": "Manual harvesting or combine", "storage": "Dry to 8% moisture"},
        }

        info = harvest_info.get(crop, harvest_info["Rice"])
        season_harvest_notes = {
            "Rabi": "Harvest during March-April in dry weather; ensure proper drying before storage",
            "Summer": "Harvest during June-July; monitor for pest attacks during storage",
            "Monsoon": "Plan harvest during dry spells; use mechanical drying if needed",
            "Autumn": "Harvest during October-November; good drying conditions expected",
        }

        info["season_note"] = season_harvest_notes.get(season, "")
        info["crop"] = crop
        info["season"] = season
        return info

    def generate_all_recommendations(
        self,
        crop="Rice",
        n=60, p=45, k=35,
        temp=25, humidity=65, rainfall=100,
        season="Monsoon",
        disease_detected=None,
        disease_risks=None,
        soil_quality=None,
        yield_prediction=None,
    ):
        fertilizer = self.get_fertilizer_advice(n, p, k, crop)
        irrigation = self.get_irrigation_advice(crop, rainfall, temp)
        pest = self.get_pest_management(disease_detected, disease_risks)
        rotation = self.get_crop_rotation(crop)
        harvest = self.get_harvest_planning(crop, season)

        priority_actions = []

        if fertilizer["recommendations"]:
            for rec in fertilizer["recommendations"]:
                if rec["status"] == "Deficient":
                    priority_actions.append(f"Apply {rec['fertilizer']} ({rec['rate']}) - {rec['nutrient']} deficient")

        if rainfall < 30 and temp > 30:
            priority_actions.append("Increase irrigation - high temperature and low rainfall detected")
        elif rainfall > 150:
            priority_actions.append("Ensure proper drainage - heavy rainfall expected")

        if disease_detected and disease_detected != "Healthy":
            priority_actions.append(f"Apply treatment for {disease_detected} - disease detected")

        if pest["source"] in ("disease_detected", "environmental_risk"):
            priority_actions.append(f"Implement pest management for {pest['disease']}")

        if not priority_actions:
            priority_actions.append("All conditions favorable — continue standard farm management")

        return {
            "crop": crop,
            "season": season,
            "fertilizer": fertilizer,
            "irrigation": irrigation,
            "pest_management": pest,
            "crop_rotation": rotation,
            "harvest_planning": harvest,
            "priority_actions": priority_actions,
            "seasonal_tip": SEASONAL_TIPS.get(season, ""),
        }
