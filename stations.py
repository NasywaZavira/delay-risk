import csv, math, os, re, time
import requests

from crosswind import RUNWAY_HEADINGS
from freshness import check_freshness
from metar_parser import parse_metar
from rules import assess

API_URL = "https://aviationweather.gov/api/data/metar"
DATA_URL = "https://davidmegginson.github.io/ourairports-data/"
HEADERS = {"User-Agent": "delay-risk-student-project"}
_cache = {"time": 0, "stations": {}}


def read_csv(name):
    """Download an OurAirports file once, then reuse the saved copy."""
    path = os.path.join("data", name)
    if not os.path.exists(path):
        response = requests.get(DATA_URL + name, headers=HEADERS, timeout=60)
        response.raise_for_status()
        os.makedirs("data", exist_ok=True)
        with open(path, "wb") as f:
            f.write(response.content)
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def runway_heading(row):
    """True heading from the file, else from coordinates, else the runway number."""
    if row["le_heading_degT"]:
        return float(row["le_heading_degT"])
    try:
        a, b, c, d = (math.radians(float(row[k])) for k in (
            "le_latitude_deg", "le_longitude_deg", "he_latitude_deg", "he_longitude_deg"))
        y = math.sin(d - b) * math.cos(c)
        x = math.cos(a) * math.sin(c) - math.sin(a) * math.cos(c) * math.cos(d - b)
        return math.degrees(math.atan2(y, x)) % 360
    except ValueError:
        pass
    # Magnetic number, close to true in Indonesia (do not reuse this worldwide)
    number = re.match(r"(\d{2})", row["le_ident"])
    return int(number.group(1)) * 10 if number else None


def load_airports():
    airports = {}
    for row in read_csv("airports.csv"):
        code = row.get("icao_code") or row["ident"]
        if row["iso_country"] == "ID" and re.fullmatch(r"W[AI][A-Z]{2}", code) and row["type"] != "closed":
            airports[code] = {"id": code, "ident": row["ident"], "name": row["name"],
                              "lat": float(row["latitude_deg"]), "lon": float(row["longitude_deg"]),
                              "runways": []}
    by_ident = {a["ident"]: a for a in airports.values()}
    for row in read_csv("runways.csv"):
        airport = by_ident.get(row["airport_ident"])
        if airport and row["closed"] != "1":
            heading = runway_heading(row)
            if heading is not None:
                airport["runways"].append((heading, row["le_ident"], row["he_ident"]))
    for code, heading in RUNWAY_HEADINGS.items():
        if code in airports:
            airports[code]["runways"] = [(heading, "05", "23")]
    return airports


def build_station(airport, metar):
    weather = parse_metar(metar)
    direction, speed = weather["wind_dir"], weather["wind_gust"] or weather["wind_speed"]
    heading = le = he = crosswind = None
    if airport["runways"]:
        heading, le, he = airport["runways"][0]
    if speed is not None and direction is not None and airport["runways"]:
        if speed == 0 or direction == "VRB":
            crosswind = float(speed)
        else:  # use the runway with the least crosswind
            crosswind, heading, le, he = min(
                (round(speed * abs(math.sin(math.radians(direction - h))), 1), h, a, b)
                for h, a, b in airport["runways"])
    weather["crosswind_kt"] = crosswind
    unchecked = not airport["runways"] and speed is not None
    result = assess({**weather, "crosswind_kt": 0} if unchecked else weather)
    result = check_freshness(result, weather["raw"])
    return {**weather, **result, "id": airport["id"], "name": airport["name"],
            "lat": airport["lat"], "lon": airport["lon"], "heading": heading,
            "le": le, "he": he, "crosswind_unchecked": unchecked}


def get_stations():
    """All Indonesian stations with a report, refreshed at most every 5 minutes."""
    if time.time() - _cache["time"] < 300:
        return _cache["stations"]
    airports = load_airports()
    codes, stations = sorted(airports), {}
    for start in range(0, len(codes), 100):
        response = requests.get(API_URL, headers=HEADERS, timeout=20, params={
            "ids": ",".join(codes[start:start + 100]), "format": "json"})
        response.raise_for_status()
        for metar in (response.json() if response.status_code != 204 else []):
            code = metar.get("icaoId")
            if code in airports:
                stations[code] = build_station(airports[code], metar)
    _cache.update(time=time.time(), stations=stations)
    return stations