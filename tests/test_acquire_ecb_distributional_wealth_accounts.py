"""Offline tests for the ECB Distributional Wealth Accounts acquisition contract."""
import sys
import unittest
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_ecb_distributional_wealth_accounts import GROUPS, INSTRUMENTS, REQUIRED_AREAS, request_url, validate_rows


def rows(areas, instruments, first="2009-Q1"):
    return [{"REF_AREA": a, "INSTR_ASSET": i, "TIME_PERIOD": first} for a in areas for i in instruments]


class AcquisitionTests(unittest.TestCase):
    def test_key_selects_households_all_areas_and_groups(self) -> None:
        url = request_url()
        key = urlparse(url).path.split("/DWA/")[1].split(".")
        self.assertEqual(key[0], "Q")
        self.assertEqual(key[1], "")  # every area
        self.assertEqual(key[2], "S14")
        self.assertEqual(key[5].split("+"), INSTRUMENTS)
        self.assertEqual(key[6].split("+"), GROUPS)
        self.assertIn("detail=dataonly", url)

    def test_accepts_complete_rows(self) -> None:
        validate_rows(rows(REQUIRED_AREAS, INSTRUMENTS))

    def test_rejects_missing_area_instrument_or_late_start(self) -> None:
        with self.assertRaises(ValueError):
            validate_rows([])
        with self.assertRaises(ValueError):
            validate_rows(rows(REQUIRED_AREAS - {"I10"}, INSTRUMENTS))
        with self.assertRaises(ValueError):
            validate_rows(rows(REQUIRED_AREAS, INSTRUMENTS[:-1]))
        with self.assertRaises(ValueError):
            validate_rows(rows(REQUIRED_AREAS, INSTRUMENTS, first="2012-Q1"))


if __name__ == "__main__":
    unittest.main()
