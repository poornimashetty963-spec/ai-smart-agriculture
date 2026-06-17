import os
import sys
import webbrowser
from api_app import app

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("DEBUG", "False").lower() == "true"
    open_browser = os.environ.get("OPEN_BROWSER", "True").lower() == "true"

    print("=" * 50)
    print("  AgriVerse AI - API Server (Module 13)")
    print("=" * 50)
    print(f"  Base URL:     http://localhost:{port}")
    print(f"  Health Check: http://localhost:{port}/api/health")
    print(f"  API Docs:     http://localhost:{port}/")
    print(f"  Debug Mode:   {debug}")
    print("=" * 50)
    print("  Available Endpoints:")
    print(f"    POST /api/crop-recommend   - Crop Recommendation")
    print(f"    POST /api/yield-predict    - Yield Prediction")
    print(f"    POST /api/soil-analyze     - Soil Analysis")
    print(f"    POST /api/disease-predict  - Disease Detection")
    print(f"    POST /api/weather-advisory - Weather Advisory")
    print(f"    POST /api/farming-recommend - Farming Advice")
    print(f"    POST /api/risk-assess      - Risk Assessment")
    print(f"    GET  /api/weather/current  - Live Weather")
    print(f"    GET  /api/history/<table>  - History by Table")
    print(f"    GET  /api/farm-info        - Farm Information")
    print(f"    GET  /api/health           - Health Status")
    print("=" * 50)

    if open_browser:
        webbrowser.open(f"http://localhost:{port}")

    app.run(host="0.0.0.0", port=port, debug=debug)
