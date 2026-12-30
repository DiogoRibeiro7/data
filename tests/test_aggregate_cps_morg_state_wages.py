"""Offline tests of the CPS MORG state-year aggregation on synthetic Stata files.

The real annual extracts (about 50-150 MB each) are not stored here; the workflow
build-cps-morg-state-wages.yml downloads them, checks their pins and compares the built tables.
"""

from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import aggregate_cps_morg_state_wages as morg  # noqa: E402


def write_year(directory: Path, year: int, frame: pd.DataFrame) -> Path:
    path = directory / morg.file_name(year)
    frame.to_stata(path, write_index=False, version=118)
    return path


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


class QuantileTest(unittest.TestCase):
    def test_equal_weights(self) -> None:
        v = np.arange(1.0, 11.0)
        self.assertEqual(morg.weighted_quantiles(v, np.ones(10), [0.1, 0.5, 0.9, 1.0]), [1.0, 5.0, 9.0, 10.0])

    def test_weights_shift_the_median(self) -> None:
        # Three quarters of the weight sits on 2.0, so the median is 2.0.
        self.assertEqual(morg.weighted_quantiles(np.array([1.0, 2.0, 3.0]), np.array([1.0, 6.0, 1.0]), [0.5]), [2.0])

    def test_order_does_not_matter(self) -> None:
        v, w = np.array([5.0, 1.0, 3.0]), np.array([1.0, 1.0, 2.0])
        self.assertEqual(morg.weighted_quantiles(v, w, [0.25, 0.5, 0.75]), [1.0, 3.0, 3.0])


class CrosswalkTest(unittest.TestCase):
    def test_census_codes_cover_fifty_states_and_dc(self) -> None:
        self.assertEqual(len(morg.CENSUS_TO_FIPS), 51)
        self.assertEqual(set(morg.CENSUS_TO_FIPS.values()), set(morg.FIPS_TO_USPS))

    def test_known_codes(self) -> None:
        self.assertEqual(morg.CENSUS_TO_FIPS[93], 6)  # California
        self.assertEqual(morg.CENSUS_TO_FIPS[21], 36)  # New York
        self.assertEqual(morg.CENSUS_TO_FIPS[63], 1)  # Alabama


class BuildTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_two_years(self) -> None:
        # 1979: Census state codes, hourly rate in cents, no union questions.
        write_year(
            self.dir,
            1979,
            pd.DataFrame(
                {
                    "state": [93, 93, 93, 21],
                    "paidhre": [1, 1, 2, 2],
                    "earnhre": [300, 500, 0, 0],
                    "earnwke": [0, 0, 400, 999],
                    "uhourse": [0, 0, 40, 40],
                    "earnwt": [1.0, 1.0, 2.0, 1.0],
                }
            ),
        )
        # 1983: FIPS codes, rate already in dollars, union questions (1 yes, 2 no, -1 not asked).
        write_year(
            self.dir,
            1983,
            pd.DataFrame(
                {
                    "stfips": [6, 6, 36, 36],
                    "paidhre": [1, 2, 2, 1],
                    "earnhre": [4.0, 0.0, 0.0, 8.0],
                    "earnwke": [0.0, 500.0, 600.0, 0.0],
                    "uhourse": [0, 50, 40, 0],
                    "earnwt": [1.0, 3.0, 1.0, 1.0],
                    "unionmme": [1, 2, 2, -1],
                    "unioncov": [2, 1, 2, -1],
                }
            ),
        )
        out = self.dir / "out"
        profile = morg.build(self.dir, out, years=[1979, 1983])

        y79 = {p["year"]: p for p in profile["years"]}[1979]
        self.assertTrue(y79["earnhre_in_cents"])
        self.assertEqual(y79["state_source"], "state (Census code mapped to FIPS)")
        self.assertFalse(y79["union_available"])

        wages = {(r["year"], r["state"]): r for r in rows(out / "state_year_wages.csv")}
        ca79 = wages[("1979", "CA")]
        # CA 1979: wages 3, 5 (weight 1 each) and 10 (weight 2); median is 5, p90 is 10.
        self.assertEqual(ca79["records"], "3")
        self.assertEqual(ca79["p50"], "5.0000")
        self.assertEqual(ca79["p90"], "10.0000")
        self.assertEqual(ca79["mean"], f"{(3 + 5 + 20) / 4:.4f}")
        # NY 1979: one worker at the weekly top code.
        self.assertEqual(wages[("1979", "NY")]["share_weekly_topcoded"], "1.0000")
        self.assertEqual(wages[("1983", "CA")]["p50"], "10.0000")

        union = {(r["year"], r["state"]): r for r in rows(out / "state_year_union.csv")}
        self.assertNotIn(("1979", "CA"), union)
        ca83 = union[("1983", "CA")]
        # CA 1983: member (weight 1) and covered non-member (weight 3).
        self.assertEqual(ca83["member_rate"], "0.2500")
        self.assertEqual(ca83["coverage_rate"], "1.0000")
        # NY 1983: one valid answer (no); the worker not asked is left out.
        self.assertEqual(union[("1983", "NY")]["records"], "1")
        self.assertEqual(union[("1983", "NY")]["coverage_rate"], "0.0000")

        us = rows(out / "us_year_wages.csv")
        self.assertEqual([r["year"] for r in us], ["1979", "1983"])
        self.assertTrue(morg.compare(out, out) == [])

    def test_missing_column_is_reported(self) -> None:
        write_year(self.dir, 1980, pd.DataFrame({"state": [93], "earnwt": [1.0]}))
        with self.assertRaises(morg.BuildError) as ctx:
            morg.read_year(self.dir / morg.file_name(1980), 1980)
        self.assertIn("missing", str(ctx.exception))

    def test_unknown_census_code_is_reported(self) -> None:
        frame = pd.DataFrame({"state": [99], "paidhre": [1], "earnhre": [500], "earnwke": [0], "uhourse": [0], "earnwt": [1.0]})
        write_year(self.dir, 1981, frame)
        with self.assertRaises(morg.BuildError):
            morg.read_year(self.dir / morg.file_name(1981), 1981)


class FilesTest(unittest.TestCase):
    def test_pins(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "morg79.dta").write_bytes(b"abc")
            seen = morg.digests(d / "morg79.dta")
            ok = {"files": [{"name": "morg79.dta", "bytes": None, "sha256": None}]}
            self.assertEqual(morg.check_files(d, ok)[0]["sha256"], seen["sha256"])
            bad = {"files": [{"name": "morg79.dta", "bytes": 3, "sha256": "0" * 64}]}
            with self.assertRaises(morg.BuildError):
                morg.check_files(d, bad)

    def test_urls(self) -> None:
        u = morg.urls()
        self.assertEqual(u[0], ("morg79.dta", "https://data.nber.org/morg/annual/morg79.dta"))
        self.assertEqual(u[-1][0], "morg25.dta")
        self.assertEqual(len(u), morg.LAST - morg.FIRST + 1)
        json.dumps(u)


if __name__ == "__main__":
    unittest.main()
