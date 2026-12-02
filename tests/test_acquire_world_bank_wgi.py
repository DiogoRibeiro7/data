"""Offline tests for the Worldwide Governance Indicators acquisition contract."""
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qsl, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_world_bank_wgi import PER_PAGE, REQUIRED, SERIES, request_url, validate_payload


def payload(series, countries, pages=1):
    rows = [{"indicator": {"id": series}, "countryiso3code": c, "value": 0.5, "date": "2024"} for c in countries]
    return [{"page": 1, "pages": pages, "total": len(rows)}, rows]


class AcquisitionTests(unittest.TestCase):
    def test_urls(self) -> None:
        self.assertEqual(len(SERIES), 5)
        for s in SERIES:
            url = urlparse(request_url(s))
            self.assertTrue(url.path.endswith(f"/country/all/indicator/{s}"))
            q = dict(parse_qsl(url.query))
            self.assertEqual((q["source"], q["format"], q["per_page"]), ("3", "json", str(PER_PAGE)))

    def test_validation(self) -> None:
        s = "GOV_WGI_GE.EST"
        self.assertEqual(validate_payload(payload(s, sorted(REQUIRED | {"DEU"})), s), 6)
        with self.assertRaises(ValueError):
            validate_payload([{"message": "invalid"}], s)
        with self.assertRaises(ValueError):
            validate_payload(payload(s, sorted(REQUIRED), pages=2), s)
        with self.assertRaises(ValueError):
            validate_payload(payload("GOV_WGI_RQ.EST", sorted(REQUIRED)), s)
        with self.assertRaises(ValueError):
            validate_payload(payload(s, ["PRT", "ITA"]), s)


if __name__ == "__main__":
    unittest.main()
