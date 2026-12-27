import math

# True heading of one runway end. OurAirports leaves WIMM blank, so this comes
# from another source: Flight Plan Database lists 44.84 degrees true for runway 05.
# The other end (23) gives the same crosswind.
RUNWAY_HEADINGS = {"WIMM": 45}


def crosswind_kt(icao, wind_dir, wind_speed, wind_gust=None):
    """Crosswind in knots, or None if it cannot be worked out."""
    if wind_speed is None:
        return None
    speed = wind_gust or wind_speed
    if speed == 0:
        return 0.0
    if wind_dir == "VRB":  # variable wind: assume the worst case
        return float(speed)
    if wind_dir is None or icao not in RUNWAY_HEADINGS:
        return None
    angle = math.radians(wind_dir - RUNWAY_HEADINGS[icao])
    return round(speed * abs(math.sin(angle)), 1)