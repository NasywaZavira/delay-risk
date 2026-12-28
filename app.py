import requests
from flask import Flask, jsonify, render_template, request

from stations import get_stations

app = Flask(__name__)


@app.route("/")
def dashboard():
    return render_template("index.html")


@app.route("/map")
def airport_map():
    return render_template("map.html")


@app.route("/api/stations")
@app.route("/api/weather", endpoint="weather")
def api():
    try:
        stations = get_stations()
    except (requests.RequestException, ValueError, OSError) as error:
        print("Could not load weather:", error)
        return jsonify({"error": "Weather unavailable"}), 503
    if request.endpoint != "weather":
        return jsonify(list(stations.values()))
    station = stations.get(request.args.get("id", "WIMM").upper())
    if station is None:
        return jsonify({"error": "No report for this airport"}), 404
    return jsonify(station)


if __name__ == "__main__":
    app.run(debug=True)