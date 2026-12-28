import requests
from flask import Flask, jsonify, render_template

from crosswind import crosswind_kt
from freshness import check_freshness
from metar_parser import parse_metar
from rules import assess

app = Flask(__name__)

API_URL = "https://aviationweather.gov/api/data/metar"


def fetch_metar(icao):
    """Return the latest METAR for an airport, or None if unavailable."""
    try:
        response = requests.get(
            API_URL,
            params={"ids": icao, "format": "json"},
            headers={"User-Agent": "delay-risk-student-project"},
            timeout=10,
        )
        response.raise_for_status()
        if response.status_code == 204:  # no report for this airport
            return None
        data = response.json()
    except (requests.RequestException, ValueError) as error:
        print("Could not fetch weather:", error)
        return None

    return data[0] if data else None


@app.route("/")
def dashboard():
    return render_template("index.html")


@app.route("/api/weather")
def home():
    metar = fetch_metar("WIMM")
    if metar is None:
        return jsonify({"error": "Weather unavailable"}), 503
    print(metar)
    weather = parse_metar(metar)
    weather["crosswind_kt"] = crosswind_kt(
        "WIMM", weather["wind_dir"], weather["wind_speed"], weather["wind_gust"]
    )
    weather.update(check_freshness(assess(weather), weather["raw"]))
    return jsonify(weather)


if __name__ == "__main__":
    app.run(debug=True)