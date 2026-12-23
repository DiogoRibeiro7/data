"""Offline regression checks for market-outcome snapshot registration."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_innovation_convergence import WDI_MARKET_COUNTRIES
from promote_reviewed_market_outcomes import check_coverage


def annual_grid(first: int | None, last: int | None) -> dict[str, int | None]:
    """Build a synthetic complete requested grid with explicit missing values."""
    observed = 0 if first is None or last is None else last - first + 1
    return {
        "requested": 30, "records": 30, "observed": observed,
        "explicit_nulls": 30 - observed, "absent": 0,
        "first_observed": first, "last_observed": last,
    }


class ReviewedMarketOutcomesTests(unittest.TestCase):
    def test_export_grid_and_nulls(self) -> None:
        counts = {c: annual_grid(2007, 2024) for c in WDI_MARKET_COUNTRIES}
        check_coverage("TX.VAL.TECH.MF.ZS", counts)
        counts["CHN"]["first_observed"] = 2006
        with self.assertRaisesRegex(ValueError, "High-tech export coverage"):
            check_coverage("TX.VAL.TECH.MF.ZS", counts)
        counts.pop("WLD")
        with self.assertRaisesRegex(ValueError, "geography grid"):
            check_coverage("TX.VAL.TECH.MF.ZS", counts)

    def test_real_manufacturing_china_gap_not_silently_filled(self) -> None:
        counts = {c: annual_grid(1995, 2024) for c in WDI_MARKET_COUNTRIES}
        counts.update({
            "BGR": annual_grid(None, None),
            "CHN": annual_grid(2015, 2015),
            "USA": annual_grid(1997, 2024),
            "WLD": annual_grid(1997, 2024),
            "AUT": annual_grid(2000, 2024),
        })
        check_coverage("NV.IND.MANF.KD", counts)
        counts["CHN"] = annual_grid(2016, 2016)
        with self.assertRaisesRegex(ValueError, "China real manufacturing coverage"):
            check_coverage("NV.IND.MANF.KD", counts)


if __name__ == "__main__":
    unittest.main()
