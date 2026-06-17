# 🌾 AgriVerse AI — Smart Agriculture Advisory System

AI-powered agriculture advisory system for crop recommendation, yield prediction, soil analysis, weather advisory, disease detection, risk assessment, and smart farming recommendations.

## Features

- **Crop Recommendation** — ML-based crop suitability using soil and environmental data
- **Yield Prediction** — Expected production estimates (tons/acre)
- **Soil Analysis** — Nutrient levels, pH, soil type, fertility scoring
- **Weather Advisory** — Risk assessment and seasonal recommendations
- **Disease Detection** — Environmental risk + OpenCV leaf image analysis
- **Farming Advisor** — Fertilizer, irrigation, pest management, crop rotation, harvest planning
- **Risk Assessment** — Multi-dimensional farm risk evaluation
- **Farm Records** — Persistent SQLite storage with export (CSV/Excel/JSON)

## Tech Stack

Streamlit · Scikit-learn · Pandas · NumPy · Plotly · OpenCV · SQLite

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deployment

### Docker

```bash
docker build -t agriverse-ai .
docker run -p 8501:8501 agriverse-ai
```

### Streamlit Community Cloud

1. Push this repo to GitHub
2. Go to https://share.streamlit.io
3. Connect your repo and deploy

### Render / Railway

Set build command: `pip install -r requirements.txt`
Set start command: `streamlit run app.py --server.port=$PORT`
