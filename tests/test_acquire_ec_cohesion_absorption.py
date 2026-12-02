"""Offline tests for the cohesion open data acquisition contract."""
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qsl, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_ec_cohesion_absorption import LIMIT, QUERIES, data_url, metadata_url, validate_csv


class AcquisitionTests(unittest.TestCase):
    def test_queries(self) -> None:
        self.assertEqual(len(QUERIES), 6)
        for filename, (view, params, columns) in QUERIES.items():
            self.assertTrue(filename.startswith(view))
            url = urlparse(data_url(view, params))
            self.assertEqual(url.netloc, "cohesiondata.ec.europa.eu")
            self.assertEqual(url.path, f"/resource/{view}.csv")
            q = dict(parse_qsl(url.query))
            self.assertIn("$order", q, "ordered, so that a repeated download is comparable")
            self.assertEqual(q["$limit"], str(LIMIT))
            self.assertTrue(columns)
            self.assertTrue(metadata_url(view).endswith(f"/api/views/{view}.json"))

    def test_grouped_2021_2027_query_avoids_double_counting(self) -> None:
        _, params, _ = QUERIES["3git-md5z_planned_selected_spent_2021_2027.csv"]
        q = dict(params)
        self.assertEqual(q["$where"], "dimension_type='Intervention Field'")
        self.assertEqual(q["$group"], "ms,fund,tod_cycle,tod_year")

    def test_validation(self) -> None:
        good = b"ms,fund,year\nPT,ERDF,2020\nIT,ERDF,2020\nES,CF,2020\nHR,ESF,2020\n"
        self.assertEqual(validate_csv(good, {"ms", "fund", "year"}), 4)
        with self.assertRaises(ValueError):
            validate_csv(good, {"ms", "total_spent"})
        with self.assertRaises(ValueError):
            validate_csv(b"ms,fund,year\nPT,ERDF,2020\n", {"ms"})
        names = b"country,year\nPortugal,2010\nItaly,2010\nSpain,2010\nGreece,2010\n"
        self.assertEqual(validate_csv(names, {"country"}), 4)
        with self.assertRaises(ValueError):
            validate_csv(b"", {"ms"})


if __name__ == "__main__":
    unittest.main()
