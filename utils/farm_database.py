import os
import sqlite3
import pandas as pd
from datetime import datetime
import json

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DB_PATH = os.path.join(DATA_DIR, "agriverse.db")


class FarmDatabase:
    def __init__(self, db_path=None):
        self.db_path = db_path or DB_PATH
        self.conn = None
        self._connect()
        self._create_tables()

    def _connect(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

    def _create_tables(self):
        cur = self.conn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS farm_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farm_name TEXT DEFAULT 'My Farm',
                location TEXT DEFAULT '',
                area_hectares REAL DEFAULT 1.0,
                soil_type TEXT DEFAULT '',
                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS soil_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER DEFAULT 1,
                nitrogen REAL, phosphorus REAL, potassium REAL,
                ph REAL, organic_carbon REAL,
                soil_type TEXT, quality_label TEXT, quality_score INTEGER,
                fertility_label TEXT, overall_health TEXT,
                created_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (record_id) REFERENCES farm_records(id)
            );

            CREATE TABLE IF NOT EXISTS crop_recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER DEFAULT 1,
                crop TEXT, confidence REAL, rank INTEGER,
                nitrogen REAL, phosphorus REAL, potassium REAL,
                temperature REAL, humidity REAL, ph REAL, rainfall REAL,
                created_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (record_id) REFERENCES farm_records(id)
            );

            CREATE TABLE IF NOT EXISTS yield_predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER DEFAULT 1,
                crop TEXT, predicted_yield REAL, yield_quality TEXT,
                nitrogen REAL, phosphorus REAL, potassium REAL,
                temperature REAL, humidity REAL, ph REAL, rainfall REAL,
                created_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (record_id) REFERENCES farm_records(id)
            );

            CREATE TABLE IF NOT EXISTS disease_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER DEFAULT 1,
                crop TEXT, disease_detected TEXT, confidence REAL,
                risk_level TEXT, temperature REAL, humidity REAL, rainfall REAL,
                created_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (record_id) REFERENCES farm_records(id)
            );

            CREATE TABLE IF NOT EXISTS weather_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER DEFAULT 1,
                temperature REAL, humidity REAL, rainfall REAL,
                wind_speed REAL, season TEXT, condition TEXT,
                risk_level TEXT, risk_score INTEGER,
                created_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (record_id) REFERENCES farm_records(id)
            );

            CREATE TABLE IF NOT EXISTS farming_recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER DEFAULT 1,
                crop TEXT, season TEXT,
                priority_actions TEXT,
                irrigation_method TEXT,
                harvest_duration TEXT,
                created_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (record_id) REFERENCES farm_records(id)
            );

            CREATE TABLE IF NOT EXISTS risk_assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER DEFAULT 1,
                overall_level TEXT, overall_score INTEGER,
                soil_risk TEXT, weather_risk TEXT, yield_risk TEXT,
                disease_risk TEXT, water_risk TEXT, market_risk TEXT,
                created_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (record_id) REFERENCES farm_records(id)
            );

            INSERT OR IGNORE INTO farm_records (id, farm_name) VALUES (1, 'My Farm');
        """)
        self.conn.commit()

    def save_soil_report(self, data):
        cur = self.conn.cursor()
        cur.execute("""
            INSERT INTO soil_reports
            (record_id, nitrogen, phosphorus, potassium, ph, organic_carbon,
             soil_type, quality_label, quality_score, fertility_label, overall_health)
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get("nitrogen", data.get("n", 0)),
            data.get("phosphorus", data.get("p", 0)),
            data.get("potassium", data.get("k", 0)),
            data.get("ph_value", data.get("ph", 0)),
            data.get("organic_carbon", data.get("oc", 0)),
            data.get("soil_type", ""),
            data.get("quality_label", ""),
            data.get("quality_score", 0),
            data.get("fertility_label", ""),
            data.get("overall_health", data.get("health_label", "")),
        ))
        self.conn.commit()
        return cur.lastrowid

    def save_crop_recommendation(self, crop, confidence, rank, inputs):
        cur = self.conn.cursor()
        cur.execute("""
            INSERT INTO crop_recommendations
            (record_id, crop, confidence, rank, nitrogen, phosphorus,
             potassium, temperature, humidity, ph, rainfall)
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            crop, confidence, rank,
            inputs.get("n", 0), inputs.get("p", 0), inputs.get("k", 0),
            inputs.get("temp", 0), inputs.get("humidity", 0),
            inputs.get("ph", 0), inputs.get("rainfall", 0),
        ))
        self.conn.commit()
        return cur.lastrowid

    def save_yield_prediction(self, crop, predicted_yield, quality, inputs):
        cur = self.conn.cursor()
        cur.execute("""
            INSERT INTO yield_predictions
            (record_id, crop, predicted_yield, yield_quality, nitrogen,
             phosphorus, potassium, temperature, humidity, ph, rainfall)
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            crop, predicted_yield, quality,
            inputs.get("n", 0), inputs.get("p", 0), inputs.get("k", 0),
            inputs.get("temp", 0), inputs.get("humidity", 0),
            inputs.get("ph", 0), inputs.get("rainfall", 0),
        ))
        self.conn.commit()
        return cur.lastrowid

    def save_disease_report(self, data, crop, inputs):
        cur = self.conn.cursor()
        cur.execute("""
            INSERT INTO disease_reports
            (record_id, crop, disease_detected, confidence, risk_level,
             temperature, humidity, rainfall)
            VALUES (1, ?, ?, ?, ?, ?, ?, ?)
        """, (
            crop,
            data.get("disease_detected", ""),
            data.get("confidence", 0),
            data.get("risk_level", ""),
            inputs.get("temp", 0), inputs.get("humidity", 0), inputs.get("rainfall", 0),
        ))
        self.conn.commit()
        return cur.lastrowid

    def save_weather_report(self, data, inputs):
        cur = self.conn.cursor()
        cur.execute("""
            INSERT INTO weather_reports
            (record_id, temperature, humidity, rainfall, wind_speed,
             season, condition, risk_level, risk_score)
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            inputs.get("temp", 0), inputs.get("humidity", 0),
            inputs.get("rainfall", 0), inputs.get("wind", 0),
            inputs.get("season", ""), inputs.get("condition", ""),
            data.get("risk_level", ""), data.get("risk_score", 0),
        ))
        self.conn.commit()
        return cur.lastrowid

    def save_farming_recommendation(self, data):
        cur = self.conn.cursor()
        cur.execute("""
            INSERT INTO farming_recommendations
            (record_id, crop, season, priority_actions, irrigation_method, harvest_duration)
            VALUES (1, ?, ?, ?, ?, ?)
        """, (
            data.get("crop", ""),
            data.get("season", ""),
            json.dumps(data.get("priority_actions", [])),
            data.get("irrigation", {}).get("method", ""),
            data.get("harvest_planning", {}).get("duration", ""),
        ))
        self.conn.commit()
        return cur.lastrowid

    def save_risk_assessment(self, overall_level, overall_score, details):
        cur = self.conn.cursor()
        risk_map = {d["category"]: d["level"] for d in details}
        cur.execute("""
            INSERT INTO risk_assessments
            (record_id, overall_level, overall_score,
             soil_risk, weather_risk, yield_risk,
             disease_risk, water_risk, market_risk)
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            overall_level, overall_score,
            risk_map.get("Soil Risk", ""),
            risk_map.get("Weather Risk", ""),
            risk_map.get("Yield Risk", ""),
            risk_map.get("Disease Risk", ""),
            risk_map.get("Water Risk", ""),
            risk_map.get("Market Risk", ""),
        ))
        self.conn.commit()
        return cur.lastrowid

    def get_soil_reports(self, limit=20):
        return pd.read_sql("SELECT * FROM soil_reports ORDER BY created_at DESC LIMIT ?", self.conn, params=(limit,))

    def get_crop_recommendations(self, limit=20):
        return pd.read_sql("SELECT * FROM crop_recommendations ORDER BY created_at DESC LIMIT ?", self.conn, params=(limit,))

    def get_yield_predictions(self, limit=20):
        return pd.read_sql("SELECT * FROM yield_predictions ORDER BY created_at DESC LIMIT ?", self.conn, params=(limit,))

    def get_disease_reports(self, limit=20):
        return pd.read_sql("SELECT * FROM disease_reports ORDER BY created_at DESC LIMIT ?", self.conn, params=(limit,))

    def get_weather_reports(self, limit=20):
        return pd.read_sql("SELECT * FROM weather_reports ORDER BY created_at DESC LIMIT ?", self.conn, params=(limit,))

    def get_farming_recommendations(self, limit=20):
        return pd.read_sql("SELECT * FROM farming_recommendations ORDER BY created_at DESC LIMIT ?", self.conn, params=(limit,))

    def get_risk_assessments(self, limit=20):
        return pd.read_sql("SELECT * FROM risk_assessments ORDER BY created_at DESC LIMIT ?", self.conn, params=(limit,))

    def get_all_tables_summary(self):
        tables = [
            "soil_reports", "crop_recommendations", "yield_predictions",
            "disease_reports", "weather_reports", "farming_recommendations", "risk_assessments",
        ]
        summary = {}
        for table in tables:
            try:
                count = pd.read_sql(f"SELECT COUNT(*) as cnt FROM {table}", self.conn).iloc[0]["cnt"]
                summary[table] = int(count)
            except:
                summary[table] = 0
        return summary

    def export_to_csv(self, table_name):
        if table_name == "all":
            tables = [
                "soil_reports", "crop_recommendations", "yield_predictions",
                "disease_reports", "weather_reports", "farming_recommendations", "risk_assessments",
            ]
            paths = {}
            for t in tables:
                try:
                    df = pd.read_sql(f"SELECT * FROM {t}", self.conn)
                    path = os.path.join(DATA_DIR, f"{t}.csv")
                    df.to_csv(path, index=False)
                    paths[t] = path
                except:
                    pass
            return paths
        try:
            df = pd.read_sql(f"SELECT * FROM {table_name}", self.conn)
            path = os.path.join(DATA_DIR, f"{table_name}.csv")
            df.to_csv(path, index=False)
            return {table_name: path}
        except:
            return {}

    def update_farm_info(self, name=None, location=None, area=None, soil_type=None):
        cur = self.conn.cursor()
        updates = []
        values = []
        if name:
            updates.append("farm_name = ?"); values.append(name)
        if location:
            updates.append("location = ?"); values.append(location)
        if area:
            updates.append("area_hectares = ?"); values.append(area)
        if soil_type:
            updates.append("soil_type = ?"); values.append(soil_type)
        if updates:
            updates.append("updated_at = datetime('now')")
            values.append(1)
            cur.execute(f"UPDATE farm_records SET {', '.join(updates)} WHERE id = ?", values)
            self.conn.commit()

    def get_farm_info(self):
        try:
            return pd.read_sql("SELECT * FROM farm_records WHERE id = 1", self.conn).iloc[0].to_dict()
        except:
            return {"farm_name": "My Farm", "location": "", "area_hectares": 1.0, "soil_type": ""}

    def clear_table(self, table_name):
        cur = self.conn.cursor()
        cur.execute(f"DELETE FROM {table_name}")
        self.conn.commit()

    def close(self):
        if self.conn:
            self.conn.close()
