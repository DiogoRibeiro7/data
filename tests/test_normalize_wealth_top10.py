"""Offline reproduction and coverage checks for the reviewed wealth snapshot."""
from __future__ import annotations

import csv
import hashlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import normalize_wealth_top10 as normalizer

EXPECTED_SHA256 = "e9734f9fbf02ab5b6a7985190d15bd7f3f2a16977edd92aed0da62042baeec19"


class WealthNormalizationTests(unittest.TestCase):
    def test_exact_reproduction(self) -> None:
        payload = normalizer.normalize(normalizer.SOURCE)
        self.assertEqual(payload, normalizer.OUTPUT.read_bytes())
        self.assertEqual(hashlib.sha256(payload).hexdigest(), EXPECTED_SHA256)

    def test_coverage_and_original_values(self) -> None:
        payload = normalizer.normalize(normalizer.SOURCE)
        rows = list(csv.DictReader(io.StringIO(payload.decode("utf-8"))))
        keys = {(r["ccode"], int(r["year"])) for r in rows}
        self.assertEqual(len(keys), len(rows))
        self.assertEqual(len(rows), 240)
        self.assertEqual(len({r["country_name"] for r in rows}), 39)
        self.assertEqual(len({r["ccode"] for r in rows}), 39)
        self.assertEqual((min(y for _, y in keys), max(y for _, y in keys)), (1820, 2010))
        values = {(r["country_name"], int(r["year"])): r["wealth_top10_percent"]
                  for r in rows}
        self.assertEqual(values["United Kingdom", 1870], "83.7692337036133")
        self.assertEqual(values["United States", 1910], "78.4436492919922")
        self.assertEqual(values["Norway", 2000], "52.7999992370606")
        self.assertNotIn(("Portugal", 1870), values)
        # Webmapper boundary dates describe map entities, not the observation years.
        self.assertTrue(any(int(r["year"]) < int(r["start_year"]) for r in rows))
        self.assertTrue(all(0 <= float(r["wealth_top10_percent"]) <= 100 for r in rows))

    def test_wrong_workbook_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "changed.xlsx"
            path.write_bytes(b"not the pinned workbook")
            with self.assertRaisesRegex(ValueError, "SHA-256 differs"):
                normalizer.normalize(path)

    def test_coordinates(self) -> None:
        self.assertEqual(normalizer.column_number("A3", 3), 0)
        self.assertEqual(normalizer.column_number("UK3", 3), 556)
        with self.assertRaises(ValueError):
            normalizer.column_number("A4", 3)


if __name__ == "__main__":
    unittest.main()
