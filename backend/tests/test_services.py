import unittest
from datetime import datetime, timezone

from app.services.crosswind import crosswind_kt
from app.services.freshness import check_freshness
from app.services.metar_parser import parse_metar, parse_visibility
from app.services.rules import assess

CLEAR = dict(visibility_m=10000, ceiling_ft=None, crosswind_kt=7.4, weather="", has_cb=False)
RAW = "METAR WIMM 250900Z 35009KT 9999 SCT018 30/27 Q1008 NOSIG"


class DelayRiskTests(unittest.TestCase):
    def test_rules(self):
        cases = [
            ({}, "Low"),
            ({"weather": "-TSRA"}, "Likely"),
            ({"weather": "VCTS -RA"}, "Possible"),
            ({"visibility_m": 1000}, "Likely"),
            ({"ceiling_ft": 400}, "Likely"),
            ({"crosswind_kt": 20}, "Possible"),
            ({"crosswind_kt": None}, "Unavailable"),
        ]
        for change, expected in cases:
            with self.subTest(change=change):
                self.assertEqual(assess({**CLEAR, **change})["risk"], expected)

    def test_parsing_and_crosswind(self):
        self.assertEqual(parse_visibility("6+"), 10000)
        self.assertEqual(crosswind_kt("WIMM", 350, 9), 7.4)

    def test_haze_at_5000_m(self):
        raw = "METAR WIMM 281930Z 26006KT 5000 HZ SCT017 26/26 Q1012 NOSIG"
        weather = parse_metar({"rawOb": raw, "visib": 3.11, "wxString": "HZ"})
        self.assertEqual(weather["visibility_m"], 5000)
        self.assertEqual(assess({**weather, "crosswind_kt": 3.4})["risk"], "Possible")

    def test_old_report(self):
        good = assess(CLEAR)
        fresh = datetime(2026, 12, 25, 9, 30, tzinfo=timezone.utc)
        old = datetime(2026, 12, 25, 12, 0, tzinfo=timezone.utc)
        self.assertEqual(check_freshness(good, RAW, fresh)["risk"], "Low")
        self.assertEqual(check_freshness(good, RAW, old)["risk"], "Unavailable")

    def test_month_rollover(self):
        now = datetime(2027, 1, 1, 0, 30, tzinfo=timezone.utc)
        raw = "METAR WIMM 312330Z 00000KT"
        self.assertEqual(check_freshness({"risk": "Low"}, raw, now)["risk"], "Low")


if __name__ == "__main__":
    unittest.main()
