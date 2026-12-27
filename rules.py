"""Simplified, made-up thresholds for a student project. Not aviation limits."""

LOW, POSSIBLE, LIKELY = 0, 1, 2
NAMES = ["Low", "Possible", "Likely"]


def assess(weather):
    findings = []  # (level, reason)

    visibility = weather["visibility_m"]
    if visibility is not None:
        if visibility < 1500:
            findings.append((LIKELY, f"Very low visibility ({visibility} m)"))
        elif visibility <= 5000:
            findings.append((POSSIBLE, f"Reduced visibility ({visibility} m)"))

    ceiling = weather["ceiling_ft"]
    if ceiling is not None:
        if ceiling < 500:
            findings.append((LIKELY, f"Very low cloud ceiling ({ceiling} ft)"))
        elif ceiling <= 1500:
            findings.append((POSSIBLE, f"Low cloud ceiling ({ceiling} ft)"))

    crosswind = weather["crosswind_kt"]
    if crosswind is not None:
        if crosswind > 25:
            findings.append((LIKELY, f"Very strong crosswind ({crosswind} kt)"))
        elif crosswind >= 15:
            findings.append((POSSIBLE, f"Strong crosswind ({crosswind} kt)"))

    for code in weather["weather"].split():
        if code.startswith("VC"):  # "in the vicinity", not over the airport
            if "TS" in code:
                findings.append((POSSIBLE, "Thunderstorm nearby"))
        elif "TS" in code:
            findings.append((LIKELY, "Thunderstorm at the airport"))
        elif "RA" in code:
            if code.startswith("+"):
                findings.append((LIKELY, "Heavy rain"))
            elif not code.startswith("-"):
                findings.append((POSSIBLE, "Moderate rain"))

    if weather["has_cb"]:
        findings.append((POSSIBLE, "Cumulonimbus (CB) clouds"))

    level = max((found for found, _ in findings), default=LOW)

    # Never claim a lower risk when key data is missing
    if level < LIKELY and (visibility is None or crosswind is None):
        return {"risk": "Unavailable", "reasons": ["Missing visibility or wind data"]}

    reasons = [reason for found, reason in findings if found == level]
    return {"risk": NAMES[level], "reasons": reasons or ["No significant weather"]}