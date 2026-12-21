"""Offline known-answer checks for the innovation acquisition contract."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    "innovation_candidate",
    Path(__file__).resolve().parents[1] / "scripts" / "acquire_innovation_convergence.py",
)
assert SPEC is not None and SPEC.loader is not None
acq = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(acq)


def wdi(rows: list[tuple[str, int, float | None]]) -> bytes:
    indicator = "GB.XPD.RSDV.GD.ZS"
    return json.dumps([
        {"sourceid": "2", "page": 1, "pages": 1, "total": len(rows),
         "lastupdated": "2026-11-11"},
        [{"countryiso3code": c, "date": str(t), "indicator": {"id": indicator},
          "value": v} for c, t, v in rows],
    ]).encode()


def oecd(extra: str = "") -> bytes:
    header = ("STRUCTURE_ID,REF_AREA,FREQ,MEASURE,UNIT_MEASURE,PRICE_BASE,"
              "TRANSFORMATION,TIME_PERIOD,OBS_VALUE,OBS_STATUS,Measure\n")
    rows = [
        f"OECD.STI.STP:DSD_MSTI@DF_MSTI(1.3),{c},A,{m},PT_B1GQ,V,_Z,2020,1.2,P,{label}"
        for c in ("PRT", "POL")
        for m, label in (("B", "Business Enterprise Expenditure on R&D (BERD)"),
                         ("G", "Gross Domestic Expenditure on R&D (GERD)"))
    ]
    return (header + "\n".join(rows) + "\n" + extra).encode()


class InnovationTests(unittest.TestCase):
    def test_wdi_missing_distinctions(self) -> None:
        raw = wdi([("PRT", 2020, 0.0), ("PRT", 2021, None), ("POL", 2020, 2.0)])
        stamp, counts = acq.validate_wdi(raw, "GB.XPD.RSDV.GD.ZS")
        self.assertEqual(stamp, "2026-11-11")
        self.assertEqual(counts["PRT"]["observed"], 1)
        self.assertEqual(counts["PRT"]["explicit_nulls"], 1)
        self.assertEqual(counts["PRT"]["absent"], 28)
        self.assertEqual(counts["JPN"]["observed"], 0)

    def test_wdi_duplicate_and_bad_value(self) -> None:
        for rows in [
            [("PRT", 2020, 1.0), ("PRT", 2020, 2.0), ("POL", 2020, 1.0)],
            [("PRT", 2020, -1.0), ("POL", 2020, 1.0)],
        ]:
            with self.assertRaises(ValueError):
                acq.validate_wdi(wdi(rows), "GB.XPD.RSDV.GD.ZS")

    def test_oecd_scope_and_flags(self) -> None:
        result = acq.validate_oecd(oecd())
        self.assertEqual(result["coverage"]["B"]["PRT"]["observed"], 1)
        self.assertEqual(result["coverage"]["G"]["POL"]["absent"], 29)
        self.assertEqual(result["observation_status_counts"], {"P": 4})
        with self.assertRaises(ValueError):
            acq.validate_oecd(oecd().replace(b"PT_B1GQ", b"USD_PPP"))

    def test_oecd_ratio_dimensions_and_version(self) -> None:
        data = oecd().replace(b"PT_B1GQ,V,_Z", b"PT_B1GQ,_Z,_Z")
        result = acq.validate_oecd(data)
        self.assertEqual(result["price_base_transformation"]["B"], [("_Z", "_Z")])
        with self.assertRaises(ValueError):
            acq.validate_oecd(data.replace(b"DF_MSTI(1.3)", b"DF_MSTI(1.0)"))
        # A unique country-year key alone is insufficient if units change
        # across observations in the same measure.
        mixed = oecd().replace(b"PT_B1GQ,V,_Z", b"PT_B1GQ,_Z,_Z", 1)
        with self.assertRaisesRegex(ValueError, "Mixed price"):
            acq.validate_oecd(mixed)

    def test_oecd_retry_url(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(acq, "fetch", return_value=(oecd(), {})) as fetch:
                acq.acquire_oecd(Path(tmp))
            url = fetch.call_args.args[0]
            self.assertIn("DSD_MSTI@DF_MSTI,1.3/", url)
            self.assertIn(".A.B+G.PT_B1GQ..?", url)

    def test_oecd_duplicate_rejected(self) -> None:
        row = oecd().decode().splitlines()[1]
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            acq.validate_oecd(oecd(row + "\n"))

    def test_supplement_is_disjoint_and_complete_for_wdi(self) -> None:
        self.assertEqual(len(acq.EU27), 27)
        self.assertEqual(len(acq.WDI_SUPPLEMENT), 25)
        self.assertEqual(len(acq.OECD_SUPPLEMENT), 23)
        self.assertFalse(set(acq.COUNTRIES) & set(acq.WDI_SUPPLEMENT))
        self.assertFalse(set(acq.COUNTRIES) & set(acq.OECD_SUPPLEMENT))
        self.assertEqual(set(acq.EU27) - (set(acq.COUNTRIES) | set(acq.WDI_SUPPLEMENT)), set())
        self.assertEqual(
            set(acq.EU27) - (set(acq.COUNTRIES) | set(acq.OECD_SUPPLEMENT)),
            {"CYP", "MLT"},
        )
        self.assertTrue({"EUU", "CHN", "GBR"} <= set(acq.WDI_SUPPLEMENT))
        self.assertTrue({"EU27_2020", "CHN", "GBR"} <= set(acq.OECD_SUPPLEMENT))

    def test_wdi_supplement_retains_missing_eu_and_rejects_overlap(self) -> None:
        indicator = "GB.XPD.RSDV.GD.ZS"
        raw = wdi([("CHN", 2020, 2.4), ("EUU", 2020, None)])
        _, counts = acq.validate_wdi(
            raw, indicator, countries=acq.WDI_SUPPLEMENT, required=("CHN",)
        )
        self.assertEqual(counts["EUU"]["explicit_nulls"], 1)
        self.assertEqual(counts["AUT"]["absent"], 30)
        for bad in (
            wdi([("CHN", 2020, 2.4), ("PRT", 2020, 1.5)]),
            wdi([("EUU", 2020, 2.2)]),
        ):
            with self.assertRaises(ValueError):
                acq.validate_wdi(
                    bad, indicator, countries=acq.WDI_SUPPLEMENT, required=("CHN",)
                )

    def test_oecd_supplement_requires_both_primary_geographies(self) -> None:
        raw = oecd().replace(b",PRT,", b",CHN,").replace(b",POL,", b",EU27_2020,")
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(acq, "fetch", return_value=(raw, {})) as fetch:
                acq.acquire_oecd(
                    Path(tmp), countries=acq.OECD_SUPPLEMENT, required=("CHN", "EU27_2020")
                )
            key = fetch.call_args.args[0].split("/")[-1].split(".A.")[0]
            self.assertEqual(set(key.split("+")), set(acq.OECD_SUPPLEMENT))
        with self.assertRaises(ValueError):
            acq.validate_oecd(
                raw.replace(b",EU27_2020,", b",AUT,"),
                countries=acq.OECD_SUPPLEMENT,
                required_countries=("CHN", "EU27_2020"),
            )

    def test_supplement_candidate_records_release_compatibility(self) -> None:
        for release, compatible in (("2026-11-11", True), ("2026-12-13", False)):
            with self.subTest(release=release), tempfile.TemporaryDirectory() as tmp:
                output = Path(tmp) / "snapshot"

                def fixture(folder: Path, **kwargs: object) -> list[dict]:
                    self.assertEqual(kwargs["countries"], acq.WDI_SUPPLEMENT)
                    self.assertEqual(kwargs["required"], ("CHN",))
                    return [acq.save(folder, "test.json", b"{}", {}, source_updated=release)]

                with patch.object(acq, "acquire_wdi", side_effect=fixture):
                    acq.acquire("wdi", output, scope="european-paradox")
                manifest = json.loads((output / "manifest.json").read_text())
                self.assertEqual(manifest["matches_previous_wdi_release"], compatible)
                self.assertTrue(manifest["review_required"])
                self.assertEqual(manifest["countries"], list(acq.WDI_SUPPLEMENT))
                self.assertEqual(manifest["status"], "candidate-not-canonical")

    def test_output_scope_requests_new_indicators_only(self) -> None:
        self.assertEqual(len(acq.WDI_OUTPUT_COUNTRIES), 32)
        self.assertEqual(len(acq.OECD_OUTPUT_COUNTRIES), 30)
        self.assertEqual(set(acq.WDI_PUBLICATIONS), {"IP.JRN.ARTC.SC"})
        self.assertFalse(set(acq.WDI_PUBLICATIONS) & set(acq.WDI))
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "snapshot"

            def fixture(folder: Path, **kwargs: object) -> list[dict]:
                self.assertEqual(kwargs["countries"], acq.WDI_OUTPUT_COUNTRIES)
                self.assertEqual(kwargs["indicators"], acq.WDI_PUBLICATIONS)
                self.assertEqual(kwargs["required"], ("CHN", "USA", "PRT"))
                return [acq.save(folder, "test.json", b"{}", {}, source_updated="2026-11-11")]

            with patch.object(acq, "acquire_wdi", side_effect=fixture):
                acq.acquire("wdi", output, scope="european-paradox-output")
            manifest = json.loads((output / "manifest.json").read_text())
            self.assertTrue(manifest["vintage_review_required"])
            self.assertEqual(manifest["status"], "candidate-not-canonical")
            self.assertNotIn("complements", manifest)

    def test_triadic_selection_and_fractional_counts(self) -> None:
        header = (
            "STRUCTURE_ID,REF_AREA,FREQ,MEASURE,UNIT_MEASURE,PRICE_BASE,"
            "TRANSFORMATION,TIME_PERIOD,OBS_VALUE,UNIT_MULT,OBS_STATUS,Measure\n"
        )
        rows = [
            f"OECD.STI.STP:DSD_MSTI@DF_MSTI(1.3),{c},A,P_TRIAD,PATN,_Z,_Z,"
            "2020,1.25,0,E,Triadic patent families"
            for c in ("CHN", "USA", "PRT")
        ]
        raw = (header + "\n".join(rows) + "\n").encode()
        checked = acq.validate_triadic(raw)
        self.assertEqual(checked["coverage"]["CHN"]["observed"], 1)
        self.assertEqual(checked["coverage"]["EU27_2020"]["absent"], 30)
        self.assertEqual(checked["observation_status_counts"], {"E": 3})
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(acq, "fetch", return_value=(raw, {})) as fetch:
                records = acq.acquire_triadic(Path(tmp))
            self.assertIn(".A.P_TRIAD.PATN._Z._Z?", fetch.call_args.args[0])
            self.assertEqual(records[0]["path"], "msti_triadic_patent_families.csv")
        for bad in (
            raw + (rows[0] + "\n").encode(),
            raw.replace(b",PATN,", b",PT_B1GQ,"),
            raw.replace(b",_Z,_Z,", b",_Z,G1,"),
            raw.replace(b",1.25,", b",-1,"),
            raw.replace(b",USA,", b",AUT,"),
        ):
            with self.assertRaises(ValueError):
                acq.validate_triadic(bad)

    def test_market_scope_requests_new_indicators_only(self) -> None:
        self.assertEqual(len(acq.WDI_MARKET_COUNTRIES), 33)
        self.assertLessEqual(len(acq.WDI_MARKET_COUNTRIES) * len(acq.YEARS), 1000)
        self.assertEqual(set(acq.WDI_MARKET_COUNTRIES), set(acq.WDI_OUTPUT_COUNTRIES) | {"WLD"})
        self.assertEqual(set(acq.WDI_MARKET), {
            "NV.IND.MANF.KD", "NV.IND.MANF.CD", "BX.GSR.ROYL.CD",
            "BM.GSR.ROYL.CD", "TX.VAL.TECH.MF.ZS",
        })
        already_registered = set(acq.WDI) | set(acq.WDI_PUBLICATIONS) | {
            "NV.IND.MANF.ZS", "NY.GDP.MKTP.CD", "SP.POP.TOTL",
        }
        self.assertFalse(set(acq.WDI_MARKET) & already_registered)
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "snapshot"

            def fixture(folder: Path, **kwargs: object) -> list[dict]:
                self.assertEqual(kwargs["countries"], acq.WDI_MARKET_COUNTRIES)
                self.assertEqual(kwargs["required"], ("CHN", "USA", "PRT"))
                self.assertEqual(kwargs["indicators"], acq.WDI_MARKET)
                return [acq.save(folder, "test.json", b"{}", {}, source_updated="2026-12-16")]

            with patch.object(acq, "acquire_wdi", side_effect=fixture):
                acq.acquire("wdi", output, scope="european-paradox-market")
            manifest = json.loads((output / "manifest.json").read_text())
            self.assertTrue(manifest["vintage_review_required"])
            self.assertEqual(manifest["status"], "candidate-not-canonical")
            self.assertEqual(manifest["countries"], list(acq.WDI_MARKET_COUNTRIES))
            self.assertIn("world-bank-wdi-gdp-resilience-2026-11-26", manifest["reuse_existing"])
            with patch.object(acq, "fetch") as fetch:
                with self.assertRaisesRegex(ValueError, "only WDI"):
                    acq.acquire("oecd", Path(tmp) / "invalid", scope="european-paradox-market")
                fetch.assert_not_called()

    def test_signed_balance_of_payments_and_missingness(self) -> None:
        # A reported negative IP correction is valid data, not a missing value.
        for indicator in ("BX.GSR.ROYL.CD", "BM.GSR.ROYL.CD", "NV.IND.MANF.CD"):
            raw = wdi([("CHN", 2020, -3.25), ("CHN", 2021, None)]).replace(
                b"GB.XPD.RSDV.GD.ZS", indicator.encode(),
            )
            if indicator in acq.WDI_SIGNED:
                _, counts = acq.validate_wdi(
                    raw, indicator, countries=acq.WDI_MARKET_COUNTRIES, required=("CHN",)
                )
                self.assertEqual(counts["CHN"]["observed"], 1)
                self.assertEqual(counts["CHN"]["explicit_nulls"], 1)
            else:
                with self.assertRaises(ValueError):
                    acq.validate_wdi(
                        raw, indicator, countries=acq.WDI_MARKET_COUNTRIES, required=("CHN",)
                    )
        for value in (True, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                acq.finite_number(value)

    def test_market_nominal_manufacturing_requires_world_denominator(self) -> None:
        indicator = "NV.IND.MANF.CD"
        metadata = json.dumps([
            {}, [{
                "id": indicator, "name": "Manufacturing, value added (current US$)",
                "source": {"id": "2"}, "sourceNote": "National accounts",
                "sourceOrganization": "World Bank",
            }],
        ]).encode()

        def run(folder: Path, rows: list[tuple[str, int, float | None]]) -> list[dict]:
            raw = wdi(rows).replace(b"GB.XPD.RSDV.GD.ZS", indicator.encode())
            with patch.object(acq, "fetch", side_effect=[(metadata, {}), (raw, {})]):
                return acq.acquire_wdi(
                    folder, countries=acq.WDI_MARKET_COUNTRIES, required=("CHN",),
                    indicators={indicator: acq.WDI_MARKET[indicator]},
                )

        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "No required country coverage"):
                run(Path(tmp), [("CHN", 2020, 100.0)])
            records = run(Path(tmp), [("CHN", 2020, 100.0), ("WLD", 2020, 1000.0)])
            self.assertEqual(records[1]["coverage"]["WLD"]["observed"], 1)

    def test_atomic_candidate_and_no_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "snapshot"

            def fixture(folder: Path) -> list[dict]:
                return [acq.save(folder, "test.json", b"{}", {}, source_updated="2026-11-11")]

            with patch.object(acq, "acquire_wdi", side_effect=ValueError("broken")):
                with self.assertRaises(ValueError):
                    acq.acquire("wdi", output)
                self.assertFalse(output.exists())
            with patch.object(acq, "acquire_wdi", side_effect=fixture):
                acq.acquire("wdi", output)
                manifest = json.loads((output / "manifest.json").read_text())
                self.assertEqual(manifest["status"], "candidate-not-canonical")
                self.assertTrue(manifest["review_required"])
                self.assertEqual((output / "test.json").read_bytes(), b"{}")
                with self.assertRaises(FileExistsError):
                    acq.acquire("wdi", output)


if __name__ == "__main__":
    unittest.main()
