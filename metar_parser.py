import re


def parse_visibility(visib):
    """Convert the API's statute miles to meters. None means unknown."""
    if visib is None:
        return None
    text = str(visib)
    if text == "6+":  # more than 6 miles, about 10 km or better
        return 10000
    try:
        return round(float(text.rstrip("+")) * 1609)
    except ValueError:
        return None


def find_ceiling(clouds):
    """Lowest broken or overcast layer in feet. None means no ceiling listed."""
    bases = [
        layer["base"]
        for layer in clouds
        if layer.get("cover") in ("BKN", "OVC", "OVX") and layer.get("base") is not None
    ]
    return min(bases) if bases else None


def parse_metar(metar):
    raw = metar.get("rawOb", "")
    current = re.split(r" (?:TEMPO|BECMG)\b", raw)[0]  # ignore the forecast part
    return {
        "wind_dir": metar.get("wdir"),  # degrees, or "VRB" for variable
        "wind_speed": metar.get("wspd"),
        "wind_gust": metar.get("wgst"),  # missing when there are no gusts
        "visibility_m": parse_visibility(metar.get("visib")),
        "ceiling_ft": find_ceiling(metar.get("clouds") or []),
        "weather": metar.get("wxString") or "",  # e.g. "-RA" or "TSRA"
        "has_cb": bool(re.search(r"\b(FEW|SCT|BKN|OVC)\d{3}CB\b", current)),
        "raw": raw,
    }