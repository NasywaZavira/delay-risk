import requests
from flask import Blueprint, jsonify, request

from .services.stations import get_stations

api = Blueprint("api", __name__)


@api.get("/api/stations")
def stations():
    try:
        return jsonify(list(get_stations().values()))
    except (requests.RequestException, ValueError, OSError) as error:
        print("Could not load weather:", error)
        return jsonify({"error": "Weather unavailable"}), 503


@api.get("/api/weather")
def weather():
    try:
        stations = get_stations()
    except (requests.RequestException, ValueError, OSError) as error:
        print("Could not load weather:", error)
        return jsonify({"error": "Weather unavailable"}), 503

    station_id = request.args.get("id", "WIMM").upper()
    station = stations.get(station_id)
    if station is None:
        return jsonify({"error": "No report for this airport"}), 404
    return jsonify(station)
