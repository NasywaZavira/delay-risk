import math

RUNWAY_HEADINGS = {"WIMM": 45}


def crosswind_kt(icao, wind_dir, wind_speed, wind_gust=None):
    if wind_speed is None:
        return None
    speed = wind_gust or wind_speed
    if speed == 0:
        return 0.0
    if wind_dir == "VRB":
        return float(speed)
    if wind_dir is None or icao not in RUNWAY_HEADINGS:
        return None
    angle = math.radians(wind_dir - RUNWAY_HEADINGS[icao])
    return round(speed * abs(math.sin(angle)), 1)
