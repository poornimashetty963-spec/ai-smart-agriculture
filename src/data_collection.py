import os
import pandas as pd
import numpy as np

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
np.random.seed(42)


def generate_crop_dataset(n=500):
    crops = {
        "Rice":       {"N": (70,95),  "P": (45,65),  "K": (35,55),  "T": (24,30), "H": (78,90), "pH": (6.0,7.0), "R": (190,310)},
        "Wheat":      {"N": (40,58),  "P": (32,48),  "K": (25,40),  "T": (15,22), "H": (55,72), "pH": (6.5,7.5), "R": (60,110)},
        "Maize":      {"N": (52,70),  "P": (42,60),  "K": (32,48),  "T": (20,27), "H": (68,82), "pH": (6.0,7.0), "R": (100,150)},
        "Sugarcane":  {"N": (72,95),  "P": (60,80),  "K": (50,70),  "T": (28,36), "H": (78,92), "pH": (5.8,6.8), "R": (240,320)},
        "Cotton":     {"N": (48,65),  "P": (32,50),  "K": (28,42),  "T": (25,32), "H": (50,68), "pH": (6.8,8.0), "R": (80,120)},
        "Gram":       {"N": (32,48),  "P": (22,38),  "K": (18,32),  "T": (18,26), "H": (42,58), "pH": (6.5,7.5), "R": (42,78)},
        "Barley":     {"N": (25,42),  "P": (18,32),  "K": (15,28),  "T": (12,20), "H": (32,50), "pH": (7.2,8.5), "R": (18,52)},
        "Groundnut":  {"N": (42,60),  "P": (38,55),  "K": (32,48),  "T": (18,26), "H": (62,78), "pH": (6.0,7.0), "R": (130,170)},
        "Soybean":    {"N": (55,75),  "P": (48,65),  "K": (42,58),  "T": (22,30), "H": (68,82), "pH": (6.0,7.0), "R": (160,200)},
        "Turmeric":   {"N": (65,85),  "P": (55,75),  "K": (38,55),  "T": (24,32), "H": (74,88), "pH": (5.8,6.8), "R": (180,230)},
        "Mustard":    {"N": (48,65),  "P": (42,58),  "K": (38,52),  "T": (20,28), "H": (58,72), "pH": (6.2,7.2), "R": (110,155)},
    }
    rows = []
    for _ in range(n):
        crop = np.random.choice(list(crops.keys()))
        p = crops[crop]
        row = {
            "Nitrogen":     np.random.randint(*p["N"]),
            "Phosphorus":   np.random.randint(*p["P"]),
            "Potassium":    np.random.randint(*p["K"]),
            "Temperature":  round(np.random.uniform(*p["T"]), 1),
            "Humidity":     np.random.randint(*p["H"]),
            "pH":           round(np.random.uniform(*p["pH"]), 1),
            "Rainfall":     np.random.randint(*p["R"]),
            "Crop":         crop,
        }
        rows.append(row)
    return pd.DataFrame(rows)


def generate_soil_dataset(n=500):
    soil_types = {
        "Loamy":      {"N": (55,95),  "P": (42,78),  "K": (36,65),  "pH": (6.0,7.0), "OC": (0.8,1.8), "Sand": (30,45), "Silt": (30,40), "Clay": (22,30)},
        "Sandy Loam": {"N": (38,62),  "P": (30,52),  "K": (26,46),  "pH": (6.5,7.8), "OC": (0.5,1.2), "Sand": (45,60), "Silt": (22,32), "Clay": (16,24)},
        "Clay Loam":  {"N": (65,90),  "P": (55,78),  "K": (40,60),  "pH": (5.8,6.8), "OC": (1.0,1.8), "Sand": (28,40), "Silt": (30,38), "Clay": (26,35)},
        "Clay":       {"N": (72,95),  "P": (60,82),  "K": (50,70),  "pH": (5.8,6.5), "OC": (1.2,2.2), "Sand": (22,34), "Silt": (30,38), "Clay": (32,42)},
        "Sandy":      {"N": (25,45),  "P": (18,35),  "K": (15,30),  "pH": (7.0,8.5), "OC": (0.2,0.8), "Sand": (55,72), "Silt": (16,24), "Clay": (10,18)},
    }
    rows = []
    for _ in range(n):
        st = np.random.choice(list(soil_types.keys()))
        p = soil_types[st]
        row = {
            "Nitrogen":     np.random.randint(*p["N"]),
            "Phosphorus":   np.random.randint(*p["P"]),
            "Potassium":    np.random.randint(*p["K"]),
            "pH":           round(np.random.uniform(*p["pH"]), 1),
            "OrganicCarbon":round(np.random.uniform(*p["OC"]), 1),
            "Sand":         np.random.randint(*p["Sand"]),
            "Silt":         np.random.randint(*p["Silt"]),
            "Clay":         np.random.randint(*p["Clay"]),
            "SoilType":     st,
        }
        rows.append(row)
    return pd.DataFrame(rows)


def generate_weather_dataset(n=500):
    seasons = ["Rabi", "Summer", "Monsoon", "Autumn"]
    conditions = ["Clear", "Cloudy", "Rainy", "Stormy", "Hot"]
    season_params = {
        "Rabi":    {"T": (14,26), "H": (55,75), "R": (15,60),  "W": (6,14)},
        "Summer":  {"T": (30,40), "H": (32,50), "R": (0,20),   "W": (10,22)},
        "Monsoon": {"T": (24,32), "H": (68,90), "R": (60,250), "W": (6,24)},
        "Autumn":  {"T": (20,30), "H": (48,66), "R": (5,40),   "W": (6,14)},
    }
    rows = []
    start_date = pd.Timestamp("2024-01-01")
    for i in range(n):
        date = (start_date + pd.Timedelta(days=i * 7)).strftime("%Y-%m-%d")
        if i % 12 < 3:
            season = "Rabi"
        elif i % 12 < 6:
            season = "Summer"
        elif i % 12 < 9:
            season = "Monsoon"
        else:
            season = "Autumn"
        p = season_params[season]
        t = round(np.random.uniform(*p["T"]), 1)
        h = np.random.randint(*p["H"])
        r = np.random.randint(*p["R"])
        w = round(np.random.uniform(*p["W"]), 1)
        if season == "Monsoon" and r > 100:
            cond = np.random.choice(["Rainy", "Stormy"])
        elif season == "Summer" and t > 35:
            cond = "Hot"
        elif r > 50:
            cond = "Rainy"
        elif h > 70:
            cond = "Cloudy"
        else:
            cond = "Clear"
        rows.append({
            "Date": date, "Temperature": t, "Humidity": h,
            "Rainfall": r, "WindSpeed": w, "Season": season,
            "WeatherCondition": cond,
        })
    return pd.DataFrame(rows)


def save_dataset(df, filename):
    path = os.path.join(DATA_DIR, filename)
    df.to_csv(path, index=False)
    print(f"Saved: {filename} ({df.shape[0]} rows, {df.shape[1]} columns) -> {path}")
    return df


def load_dataset(filename):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return None
    df = pd.read_csv(path)
    print(f"\nLoaded: {filename}")
    print(f"  Shape: {df.shape}")
    print(f"  Missing values:\n{df.isnull().sum()}")
    print(f"  Data types:\n{df.dtypes}")
    return df


def explore_dataframe(df, name):
    print(f"\n{'='*55}")
    print(f"  {name} - Basic Exploration")
    print(f"{'='*55}")
    print(f"  First 5 rows:\n{df.head().to_string()}")
    print(f"\n  Summary statistics:\n{df.describe(include='all').to_string()}")
    print(f"\n  Categorical column values:")
    for col in df.columns:
        if df[col].dtype == 'object':
            print(f"    {col}: {df[col].nunique()} unique - {list(df[col].unique())}")


def main():
    print("=" * 60)
    print("  AI SMART AGRICULTURE - MODULE 3: DATA COLLECTION")
    print("=" * 60)

    os.makedirs(DATA_DIR, exist_ok=True)

    print("\n--- Generating Synthetic Agricultural Datasets ---\n")

    crop_df = save_dataset(generate_crop_dataset(500), "crop_data.csv")
    soil_df = save_dataset(generate_soil_dataset(500), "soil_data.csv")
    weather_df = save_dataset(generate_weather_dataset(500), "weather_data.csv")

    print("\n--- Loading & Exploring Datasets ---")
    crop_df = load_dataset("crop_data.csv")
    soil_df = load_dataset("soil_data.csv")
    weather_df = load_dataset("weather_data.csv")

    if crop_df is not None:
        explore_dataframe(crop_df, "CROP RECOMMENDATION DATASET")
    if soil_df is not None:
        explore_dataframe(soil_df, "SOIL HEALTH DATASET")
    if weather_df is not None:
        explore_dataframe(weather_df, "WEATHER DATASET")

    print(f"\n{'='*55}")
    print("  DATASET COLLECTION SUMMARY")
    print(f"{'='*55}")
    datasets = {"crop_data.csv": crop_df, "soil_data.csv": soil_df, "weather_data.csv": weather_df}
    for name, df in datasets.items():
        if df is not None:
            print(f"    {name:25s} -> {df.shape[0]:4d} rows, {df.shape[1]} columns")
    print(f"\n  Datasets saved in: {DATA_DIR}")
    print("  Module 3 - Agriculture Dataset Collection: COMPLETE")


if __name__ == "__main__":
    main()
