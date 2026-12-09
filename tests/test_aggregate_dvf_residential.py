"""Offline tests of the DVF residential aggregation on a synthetic file.

The real DVF files are personal data and are not stored here; the workflow
verify-dvf-residential-aggregate.yml rebuilds the stored aggregate from them.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import aggregate_dvf_residential as dvf  # noqa: E402

DATASET = ROOT / "datasets" / "dgfip-dvf-residential-monthly-2026-10-12"

HEADER = (
    "Identifiant de document|Reference document|1 Articles CGI|2 Articles CGI|3 Articles CGI|"
    "4 Articles CGI|5 Articles CGI|No disposition|Date mutation|Nature mutation|Valeur fonciere|"
    "No voie|B/T/Q|Type de voie|Code voie|Voie|Code postal|Commune|Code departement|Code commune|"
    "Prefixe de section|Section|No plan|No Volume|1er lot|Surface Carrez du 1er lot|2eme lot|"
    "Surface Carrez du 2eme lot|3eme lot|Surface Carrez du 3eme lot|4eme lot|"
    "Surface Carrez du 4eme lot|5eme lot|Surface Carrez du 5eme lot|Nombre de lots|"
    "Code type local|Type local|Identifiant local|Surface reelle bati|Nombre pieces principales|"
    "Nature culture|Nature culture speciale|Surface terrain"
)


def row(date, nature, price, dep, commune, section, plan, type_code="", surface="", rooms="",
        lot="", disposition="000001"):
    fields = [""] * 43
    fields[7], fields[8], fields[9], fields[10] = disposition, date, nature, price
    fields[18], fields[19], fields[21], fields[22] = dep, commune, section, plan
    fields[24] = lot
    fields[35] = type_code
    fields[36] = {"1": "Maison", "2": "Appartement", "3": "Dépendance", "4": "Local"}.get(type_code, "")
    fields[38], fields[39] = surface, rooms
    return "|".join(fields)


def fixture_rows() -> list[str]:
    rennes = ("35", "238")
    rows = []
    # House on two parcels with two cultures each: one sale, one dwelling.
    for plan in ("10", "11"):
        local = ("1", "100", "4") if plan == "10" else ("", "", "")
        for _culture in ("S", "J"):
            rows.append(row("03/03/2025", "Vente", "200000,00", *rennes, "AB", plan, *local))
    # Flat with a cellar: one sale.
    flat = ("15/03/2025", "Vente", "150000,00", *rennes, "AC", "5")
    rows.append(row(*flat, "2", "50", "2", "12"))
    rows.append(row(*flat, "3", "", "", "40"))
    # Two flats sold together: excluded.
    pair = ("20/03/2025", "Vente", "300000,00", *rennes, "AC", "6")
    rows.append(row(*pair, "2", "40", "2", "1"))
    rows.append(row(*pair, "2", "45", "2", "2"))
    # Flat with a shop: excluded.
    mixed = ("21/03/2025", "Vente", "400000,00", *rennes, "AC", "7")
    rows.append(row(*mixed, "2", "60", "3", "1"))
    rows.append(row(*mixed, "4", "80", "", "2"))
    # New flat sold off plan (VEFA).
    vefa = "Vente en l'état futur d'achèvement"
    rows.append(row("02/04/2025", vefa, "250000,00", "35", "240", "ZA", "1", "2", "62", "3", "101"))
    # Exchange: ignored. Zero price: dropped.
    rows.append(row("02/04/2025", "Echange", "100000,00", "35", "240", "ZA", "2", "1", "90", "4"))
    rows.append(row("03/04/2025", "Vente", "0,00", "35", "240", "ZA", "3", "1", "90", "4"))
    # Single-digit département code and a sale outside the window.
    rows.append(row("05/04/2025", "Vente", "120000,00", "1", "053", "B", "9", "1", "80", "4"))
    rows.append(row("05/04/2022", "Vente", "120000,00", "1", "053", "B", "9", "1", "80", "4"))
    return rows


def write_zip(folder: Path, name: str, rows: list[str]) -> Path:
    path = folder / name
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(name.removesuffix(".zip"), "\n".join([HEADER, *rows]) + "\n")
    return path


class ParsingTests(unittest.TestCase):
    def test_numbers_months_and_departements(self) -> None:
        self.assertAlmostEqual(dvf.french_number("123456,78"), 123456.78)
        self.assertIsNone(dvf.french_number(""))
        self.assertEqual(dvf.deed_month("05/04/2025"), "2025-04")
        self.assertIsNone(dvf.deed_month("2025-04-05"))
        self.assertEqual(dvf.departement_code("1"), "01")
        self.assertEqual(dvf.departement_code("2a"), "2A")
        self.assertEqual(dvf.departement_code("971"), "971")

    def test_quantile_is_type_7(self) -> None:
        self.assertAlmostEqual(dvf.quantile([1.0, 2.0, 3.0, 4.0], 0.5), 2.5)
        self.assertAlmostEqual(dvf.quantile([1.0, 2.0, 3.0, 4.0], 0.25), 1.75)
        self.assertAlmostEqual(dvf.quantile([5.0], 0.75), 5.0)


class AggregationTests(unittest.TestCase):
    def test_grouping_keeps_single_dwelling_sales(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = write_zip(Path(folder), "valeursfoncieres-2025.txt.zip", fixture_rows())
            sales, profile = dvf.read_sales(path, "2023-01", "2026-06")
            cells = dvf.aggregate(sales, profile)
        counts = {key: cell.sales for key, cell in cells.items()}
        self.assertEqual(counts, {
            ("35", "2025-03", "sale", "house"): 1,
            ("35", "2025-03", "sale", "flat"): 1,
            ("35", "2025-04", "vefa", "flat"): 1,
            ("01", "2025-04", "sale", "house"): 1,
        })
        self.assertAlmostEqual(cells[("35", "2025-03", "sale", "house")].price_m2[0], 2000.0)
        self.assertEqual(profile.rows, len(fixture_rows()))
        self.assertEqual(profile.natures["Echange"], 1)
        self.assertEqual(profile.dwellings_per_disposition["2"], 1)
        self.assertEqual(profile.with_commercial, 1)
        self.assertEqual(profile.unpriced, 1)

    def test_small_cells_have_no_price_statistics(self) -> None:
        cell = dvf.Cell(sales=3, prices=[1.0, 2.0, 3.0], price_m2=[10.0, 20.0, 30.0],
                        surfaces=[1.0, 1.0, 1.0])
        output = dvf.cell_row(("35", "2025-03", "sale", "flat"), cell)
        self.assertEqual(output["sales"], "3")
        self.assertEqual(output["price_sum_eur"], "")
        self.assertEqual(output["median_price_m2"], "")
        big = dvf.Cell(sales=11, prices=[1.0] * 11,
                       price_m2=[float(v) for v in range(100, 111)], surfaces=[50.0] * 11)
        self.assertEqual(dvf.cell_row(("35", "2025-03", "sale", "flat"), big)["median_price_m2"],
                         "105.0000")

    def test_checksums_outputs_and_determinism(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = write_zip(root, "valeursfoncieres-2025.txt.zip", fixture_rows())
            payload = path.read_bytes()
            pin = {"sha1": hashlib.sha1(payload).hexdigest(),
                   "sha256": hashlib.sha256(payload).hexdigest(), "url": "https://example.org/x"}
            with self.assertRaisesRegex(ValueError, "no SHA-256"):
                dvf.verified_files(root, {path.name: {"sha1": pin["sha1"]}})
            with self.assertRaisesRegex(ValueError, "differs"):
                dvf.verified_files(root, {path.name: {"sha1": "0" * 40, "sha256": pin["sha256"]}})
            out = root / "out"
            arguments = ["--dvf-root", str(root), "--output-dir", str(out)]
            dvf.main(arguments, files={path.name: pin}, months=("2023-01", "2026-06"))
            with (out / "dvf_residential_monthly.csv").open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual([(r["departement"], r["month"], r["nature"], r["type"]) for r in rows], [
                ("01", "2025-04", "sale", "house"),
                ("35", "2025-03", "sale", "flat"),
                ("35", "2025-03", "sale", "house"),
                ("35", "2025-04", "vefa", "flat"),
            ])
            profile = json.loads((out / "dvf_profile.json").read_text(encoding="utf-8"))
            self.assertEqual(profile["national_sales_by_month"], {"2025-03": 2, "2025-04": 1})
            first = (out / "dvf_residential_monthly.csv").read_bytes()
            dvf.main(arguments, files={path.name: pin}, months=("2023-01", "2026-06"))
            self.assertEqual((out / "dvf_residential_monthly.csv").read_bytes(), first)


class StoredAggregateTests(unittest.TestCase):
    """The stored files agree with the pins in the script and with each other."""

    def test_profile_names_the_pinned_inputs_and_the_aggregate(self) -> None:
        profile = json.loads((DATASET / "derived" / "dvf_profile.json").read_text(encoding="utf-8"))
        aggregate = (DATASET / "derived" / "dvf_residential_monthly.csv").read_bytes()
        self.assertEqual(profile["aggregate_sha256"], hashlib.sha256(aggregate).hexdigest())
        self.assertEqual(profile["min_price_cell"], dvf.MIN_PRICE_CELL)
        self.assertEqual(
            profile["input_digests"],
            {name: {"sha1": pin["sha1"], "sha256": pin["sha256"]} for name, pin in dvf.FILES.items()},
        )

    def test_no_price_statistic_below_the_threshold(self) -> None:
        with (DATASET / "derived" / "dvf_residential_monthly.csv").open(encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(list(rows[0]), list(dvf.OUTPUT_FIELDS))
        price_fields = dvf.OUTPUT_FIELDS[6:]
        for record in rows:
            if int(record["priced_sales"]) < dvf.MIN_PRICE_CELL:
                self.assertTrue(all(record[f] == "" for f in price_fields), record)
            self.assertTrue(dvf.MONTHS[0] <= record["month"] <= dvf.MONTHS[1])


if __name__ == "__main__":
    unittest.main()
