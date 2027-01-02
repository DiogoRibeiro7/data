"""Regression tests for the pinned fiscal snapshot."""
import tempfile
import unittest
from pathlib import Path

from scripts.derive_state_lottery_finances import normalize

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "datasets/census-state-lottery-finances-2027-01-02/raw/GS00STATEFIN02.zip"


class TestLotteryFinances(unittest.TestCase):
    def test_pinned_panel_and_accounting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "panel.csv"
            rows = normalize(ARCHIVE, out)
            self.assertEqual(len(rows), 663)
            row = next(r for r in rows if r["fiscal_year"] == 2024 and r["state_fips"] == "00")
            self.assertEqual(row["ticket_sales_usd_thousands"], 104680929)
            self.assertEqual(row["sales_less_prizes_usd_thousands"], 34510467)
            self.assertEqual(row["published_proceeds_usd_thousands"], 29657386)
            self.assertEqual(row["accounting_residual_usd_thousands"], 1)
            national_2021 = next(r for r in rows if r["fiscal_year"] == 2021 and r["state_fips"] == "00")
            self.assertEqual(national_2021["accounting_residual_usd_thousands"], 914634)
            self.assertEqual(out.read_bytes(), (ARCHIVE.parent.parent / "derived/state_year_accounts.csv").read_bytes())

    def test_rejects_unpinned_input(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wrong.zip"
            path.write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError, "hash"):
                normalize(path, Path(tmp) / "out.csv")
