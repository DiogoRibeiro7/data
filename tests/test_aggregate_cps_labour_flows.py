"""Offline tests of the CPS linked-flow aggregation on synthetic public-use files.

The real files (about 115 MB each) are not stored here; the workflow
build-cps-labour-flows.yml checks them and the stored files.
"""
from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import aggregate_cps_labour_flows as cps

HEADER = [name.upper() for name in cps.COLUMNS] + ["PEEDUCA"]
STATUS = {"E": 1, "U": 4, "N": 7}


def record(
    when: tuple[int, int],
    household: str,
    part2: str,
    line: int,
    mis: int,
    sex: int,
    age: int,
    state: str,
    weight: str,
    *,
    duration: int = -1,
    interviewed: int = 1,
    person_type: int = 2,
) -> list[str]:
    return [
        household,
        part2,
        str(line),
        str(mis),
        str(when[0]),
        str(when[1]),
        str(interviewed),
        str(person_type),
        str(age),
        str(sex),
        str(STATUS[state]),
        str(duration if state == "U" else -1),
        weight,
        weight,
        "39",
    ]


def write_month(directory: Path, when: tuple[int, int], rows: list[list[str]]) -> None:
    with (directory / cps.file_name(when)).open("w", newline="", encoding="latin-1") as handle:
        writer = csv.writer(handle)
        writer.writerow(HEADER)
        writer.writerows(rows)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


class Window:
    def __init__(self, first: tuple[int, int], last: tuple[int, int], missing: tuple[tuple[int, int], ...]) -> None:
        self.values = (first, last, missing)

    def __enter__(self) -> None:
        self.saved = (cps.FIRST, cps.LAST, cps.NOT_COLLECTED)
        cps.FIRST, cps.LAST, cps.NOT_COLLECTED = self.values

    def __exit__(self, *exc: object) -> None:
        cps.FIRST, cps.LAST, cps.NOT_COLLECTED = self.saved


class CalendarTest(unittest.TestCase):
    def test_names_and_gap(self) -> None:
        self.assertEqual(cps.file_name((2025, 10)), "oct25pub.csv")
        self.assertEqual(cps.shift((2024, 11), 3), (2025, 2))
        self.assertEqual(cps.shift((2025, 1), -1), (2024, 12))
        names = [name for name, _ in cps.urls()]
        self.assertEqual(names[0], "jan24pub.csv")
        self.assertEqual(names[-1], "sep26pub.csv")
        self.assertNotIn("oct25pub.csv", names)
        self.assertEqual(len(names), 32)
        self.assertTrue(cps.urls()[0][1].endswith("/2024/basic/jan24pub.csv"))

    def test_bands(self) -> None:
        self.assertEqual([cps.age_band(a) for a in (16, 22, 54, 55, 74, 85)], ["16-19", "20-24", "25-54", "55-64", "65-74", "75+"])
        self.assertEqual([cps.duration_band(w) for w in (None, -1, 0, 4, 5, 26, 27, 53, 119)],
                         ["unknown", "unknown", "00-04", "00-04", "05-14", "15-26", "27-52", "53+", "53+"])
        self.assertEqual(cps.amount(10_000_005), "1000.0005")


class FlowsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.input = self.root / "in"
        self.input.mkdir()
        jan, feb, mar, apr = (2024, 1), (2024, 2), (2024, 3), (2024, 4)
        h1, h2, h3, h4, h5, h6 = ("123", "10011"), ("456", "10021"), ("789", "10031"), ("321", "10041"), ("654", "10051"), ("987", "10061")
        # January stores weights as integers with four implied decimals, the later files with decimals.
        w_int, w_dec = "10000000", "1000.0000"
        write_month(self.input, jan, [
            record(jan, *h1, 1, 1, 1, 30, "E", w_int),
            record(jan, *h1, 2, 1, 2, 45, "N", w_int),
            record(jan, *h1, 3, 1, 1, 10, "N", w_int, person_type=1),
            record(jan, *h2, 1, 5, 2, 60, "U", w_int, duration=30),
            record(jan, *h3, 1, 1, 1, 25, "E", w_int),
            record(jan, *h4, 1, 3, 1, 50, "E", w_int),
            record(jan, *h5, 1, 2, 1, 40, "E", w_int),
            record(jan, *h5, 1, 2, 1, 40, "E", w_int),
            record(jan, *h6, 1, 2, 2, 33, "E", w_int, interviewed=2),
        ])
        write_month(self.input, feb, [
            record(feb, *h1, 1, 2, 1, 30, "E", w_dec),
            record(feb, *h1, 2, 2, 2, 45, "N", w_dec),
            record(feb, *h2, 1, 6, 2, 60, "U", w_dec, duration=34),
            record(feb, *h3, 1, 2, 2, 25, "E", w_dec),
            record(feb, *h4, 1, 4, 1, 50, "N", w_dec),
        ])
        write_month(self.input, mar, [
            record(mar, *h1, 1, 3, 1, 31, "U", w_dec, duration=2),
            record(mar, *h1, 2, 3, 2, 45, "N", w_dec),
            record(mar, *h2, 1, 7, 2, 61, "E", w_dec),
            record(mar, *h3, 1, 3, 1, 25, "E", w_dec),
        ])
        write_month(self.input, apr, [
            record(apr, *h1, 1, 4, 1, 31, "E", w_dec),
            record(apr, *h1, 2, 4, 2, 46, "N", w_dec),
            record(apr, *h2, 1, 8, 2, 61, "E", w_dec),
            record(apr, *h3, 1, 4, 1, 25, "E", w_dec),
        ])
        self.output = self.root / "out"
        with Window(jan, apr, ()):
            self.profile = cps.build(self.input, self.output)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_month_diagnostics(self) -> None:
        jan = self.profile["files"][0]
        self.assertEqual(jan["eligible"], 5)
        self.assertEqual(jan["duplicate_identifiers"], 1)
        self.assertEqual(jan["not_interviewed"], 1)
        self.assertEqual(jan["not_adult_civilian"], 1)
        self.assertEqual(jan["weights"], "four implied decimals")
        self.assertEqual(self.profile["files"][1]["weights"], "stored with decimals")

    def test_monthly_flows(self) -> None:
        rows = [r for r in read_csv(self.output / "monthly_flows.csv") if r["month"] == "2024-01"]
        flows = {(r["mis"], r["from_state"], r["u_duration"], r["to_state"]): r for r in rows}
        self.assertEqual(sorted(flows), [("1", "E", "-", "E"), ("1", "N", "-", "N"), ("3", "E", "-", "N"), ("5", "U", "27-52", "U")])
        self.assertEqual(flows[("1", "E", "-", "E")]["weight_composite"], "1000.0000")
        self.assertEqual(flows[("1", "E", "-", "E")]["weight_longitudinal"], "1000.0000")
        march = [r for r in read_csv(self.output / "monthly_flows.csv") if r["month"] == "2024-03"]
        unemployed = [r for r in march if r["from_state"] == "U"]
        self.assertEqual([(r["u_duration"], r["to_state"]) for r in unemployed], [("00-04", "E")])
        self.assertEqual(sum(int(r["persons"]) for r in read_csv(self.output / "monthly_flows.csv")), 4 + 3 + 4)

    def test_linkage_counts_inconsistent_links(self) -> None:
        rows = {(r["month"], r["lag"], r["mis"]): r for r in read_csv(self.output / "linkage.csv")}
        jan_mis1 = rows[("2024-01", "1", "1")]
        self.assertEqual((jan_mis1["eligible"], jan_mis1["found"], jan_mis1["consistent"]), ("3", "3", "2"))
        jan_q = rows[("2024-01", "3", "1")]
        self.assertEqual((jan_q["eligible"], jan_q["found"], jan_q["consistent"]), ("3", "3", "3"))
        self.assertNotIn(("2024-01", "3", "3"), rows)

    def test_quarterly_and_paths(self) -> None:
        quarterly = {(r["mis"], r["sex"], r["from_state"], r["to_state"]): int(r["persons"]) for r in read_csv(self.output / "quarterly_flows.csv")}
        self.assertEqual(quarterly, {("1", "M", "E", "E"): 2, ("1", "F", "N", "N"): 1, ("5", "F", "U", "E"): 1})
        paths = {(r["mis"], r["path"]): r for r in read_csv(self.output / "four_month_paths.csv")}
        self.assertEqual(sorted(paths), [("1", "EEUE"), ("1", "NNNN"), ("5", "UUEE")])
        self.assertEqual(paths[("5", "UUEE")]["age_band"], "55-64")

    def test_stocks_and_totals(self) -> None:
        stocks = read_csv(self.output / "stocks.csv")
        self.assertEqual(sum(int(r["persons"]) for r in stocks), 5 + 5 + 4 + 4)
        self.assertEqual(self.profile["totals"]["four_month_paths"], 3)
        self.assertEqual(self.profile["row_counts"]["four_month_paths.csv"], 3)

    def test_compare_and_rebuild(self) -> None:
        again = self.root / "again"
        with Window((2024, 1), (2024, 4), ()):
            cps.build(self.input, again)
        self.assertEqual(cps.compare(again, self.output), [])
        (again / "stocks.csv").write_text("changed\n", encoding="utf-8")
        self.assertEqual(cps.compare(again, self.output), ["stocks.csv: differs"])


class GapTest(unittest.TestCase):
    def test_links_skip_the_missing_month(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            aug, sep, nov, dec = (2025, 8), (2025, 9), (2025, 11), (2025, 12)
            hh = ("111", "10011")
            write_month(root, aug, [record(aug, *hh, 1, 1, 1, 40, "E", "1.5")])
            write_month(root, sep, [record(sep, *hh, 1, 2, 1, 40, "E", "1.5")])
            write_month(root, nov, [record(nov, *hh, 1, 4, 1, 40, "U", "1.5", duration=3)])
            write_month(root, dec, [])
            with Window(aug, dec, ((2025, 10),)):
                self.assertEqual([name for name, _ in cps.urls()], ["aug25pub.csv", "sep25pub.csv", "nov25pub.csv", "dec25pub.csv"])
                profile = cps.build(root, root / "out")
            self.assertEqual(profile["totals"]["monthly_links"], 1)
            self.assertEqual(profile["totals"]["quarterly_links"], 1)
            self.assertEqual(profile["totals"]["four_month_paths"], 0)
            quarterly = read_csv(root / "out" / "quarterly_flows.csv")
            self.assertEqual((quarterly[0]["from_state"], quarterly[0]["to_state"], quarterly[0]["weight_composite"]), ("E", "U", "1.5000"))


class PinTest(unittest.TestCase):
    def test_check_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with Window((2024, 1), (2024, 2), ()):
                for name, _ in cps.urls():
                    (root / name).write_bytes(name.encode())
                inventory = {"files": [{"name": name, "url": url, "bytes": None, "sha256": None} for name, url in cps.urls()]}
                observed = cps.check_files(root, inventory)
                self.assertEqual([o["bytes"] for o in observed], [12, 12])
                inventory["files"][0]["sha256"] = observed[0]["sha256"]
                cps.check_files(root, inventory)
                inventory["files"][1]["bytes"] = 13
                with self.assertRaises(cps.PinError):
                    cps.check_files(root, inventory)
                with self.assertRaises(cps.PinError):
                    cps.check_files(root, {"files": inventory["files"][:1]})
            json.dumps(observed)


if __name__ == "__main__":
    unittest.main()
