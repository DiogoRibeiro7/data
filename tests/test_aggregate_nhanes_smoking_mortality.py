"""Offline tests of scripts/aggregate_nhanes_smoking_mortality.py on synthetic files."""

from __future__ import annotations

import csv
import gzip
import importlib.util
import io
import json
import struct
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from typing import Any

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "aggregate_nhanes_smoking_mortality.py"
SPEC = importlib.util.spec_from_file_location("aggregate_nhanes_smoking_mortality", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


def to_ibm(value: float | None) -> bytes:
    if value is None:
        return b"." + b"\x00" * 7
    if value == 0:
        return b"\x00" * 8
    sign = 0x80 if value < 0 else 0
    fraction = Fraction(abs(value))
    exponent = 0
    while fraction >= 1:
        fraction /= 16
        exponent += 1
    while fraction < Fraction(1, 16):
        fraction *= 16
        exponent -= 1
    mantissa = int(fraction * 2**56)
    return bytes([sign | (exponent + 64)]) + mantissa.to_bytes(7, "big")


def pad(block: bytes, filler: bytes = b" ") -> bytes:
    return block + filler * ((-len(block)) % 80)


def header(kind: str, tail: str = "000000000000000000000000000000  ") -> bytes:
    text = f"HEADER RECORD*******{kind:<8}HEADER RECORD!!!!!!!{tail}"
    assert len(text) == 80, text
    return text.encode("ascii")


def write_xport(path: Path, names: list[str], rows: list[dict[str, Any]], member: str = "DATA") -> None:
    out = io.BytesIO()
    out.write(header("LIBRARY"))
    out.write(pad(b"SAS     SAS     SASLIB  9.4     X64_7PRO" + b" " * 24 + b"01JAN26:00:00:00"))
    out.write(pad(b"01JAN26:00:00:00"))
    out.write(header("MEMBER", "000000000000000001600000000140  "))
    out.write(header("DSCRPTR"))
    out.write(pad(f"SAS     {member:<8}SASDATA 9.4     X64_7PRO".encode("ascii") + b" " * 24 + b"01JAN26:00:00:00"))
    out.write(pad(b"01JAN26:00:00:00"))
    out.write(header("NAMESTR", f"000000{len(names):04d}00000000000000000000  "))
    namestrs = b""
    for index, name in enumerate(names):
        entry = struct.pack(">hhhh", 1, 0, 8, index + 1)
        entry += name.encode("ascii").ljust(8) + b" " * 40 + b" " * 8 + struct.pack(">hhh", 0, 0, 0) + b"\x00\x00"
        entry += b" " * 8 + struct.pack(">hh", 0, 0) + struct.pack(">i", index * 8) + b"\x00" * 52
        assert len(entry) == 140
        namestrs += entry
    out.write(pad(namestrs, b"\x00"))
    out.write(header("OBS"))
    body = b"".join(b"".join(to_ibm(row.get(name)) for name in names) for row in rows)
    out.write(pad(body))
    path.write_bytes(out.getvalue())


def lmf_line(seqn: int, eligstat: int, mortstat: int | None, cause: str | None, months: int | None) -> str:
    line = [" "] * 48
    line[0:6] = f"{seqn:>6}"
    line[14] = str(eligstat)
    line[15] = "." if mortstat is None else str(mortstat)
    line[16:19] = cause if cause else "..."
    line[42:45] = "  ." if months is None else f"{months:>3}"
    return "".join(line)


class IbmTests(unittest.TestCase):
    def test_round_trip(self) -> None:
        for value in (0.0, 1.0, -2.5, 45.0, 1.3, 34044.6123, 0.001):
            decoded = module.ibm_to_float(to_ibm(value))
            self.assertIsNotNone(decoded)
            self.assertLessEqual(abs(decoded - value), abs(value) * 1e-15)

    def test_missing(self) -> None:
        self.assertIsNone(module.ibm_to_float(b"." + b"\x00" * 7))
        self.assertIsNone(module.ibm_to_float(b"A" + b"\x00" * 7))


class ClassificationTests(unittest.TestCase):
    def test_follow_up(self) -> None:
        self.assertEqual(module.follow_up(0), [0])
        self.assertEqual(module.follow_up(12), [12])
        self.assertEqual(module.follow_up(13), [12, 1])
        self.assertEqual(module.follow_up(30), [12, 12, 6])

    def test_categories(self) -> None:
        self.assertEqual(module.smoking(2, None), "never")
        self.assertEqual(module.smoking(1, 3), "former")
        self.assertEqual(module.smoking(1, 2), "current")
        self.assertIsNone(module.smoking(7, None))
        self.assertEqual(module.age_band(20), "20-24")
        self.assertEqual(module.age_band(79), "75-79")
        self.assertEqual(module.age_band(85), "80+")
        self.assertEqual(module.income_poverty(1.2999999999), "1.3-3.5")
        self.assertEqual(module.income_poverty(3.49), "1.3-3.5")
        self.assertEqual(module.prior_disease([2, 2, 1]), "yes")
        self.assertEqual(module.prior_disease([2, 2]), "no")
        self.assertEqual(module.prior_disease([2, 9]), "unknown")

    def test_weights(self) -> None:
        self.assertEqual(module.weight_units(1999, {"WTINT4YR": 1000.5, "WTINT2YR": 9.0}), 20_010_000)
        self.assertEqual(module.weight_units(2017, {"WTINT4YR": None, "WTINT2YR": 1000.5}), 10_005_000)
        self.assertEqual(module.amount(20_010_000), "200.10000")


class BuildTests(unittest.TestCase):
    def test_build_on_synthetic_cycles(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            inputs = root / "inputs"
            inputs.mkdir()
            for year, suffix in module.CYCLES:
                base = year * 10
                demo = [
                    {"SEQN": base + 1, "RIDAGEYR": 52, "RIAGENDR": 1, "RIDRETH1": 3, "DMDEDUC2": 4,
                     "INDFMPIR": 2.0, "WTINT2YR": 100.0, "WTINT4YR": 50.0},
                    {"SEQN": base + 2, "RIDAGEYR": 53, "RIAGENDR": 1, "RIDRETH1": 3, "DMDEDUC2": 4,
                     "INDFMPIR": 2.0, "WTINT2YR": 200.0, "WTINT4YR": 100.0},
                    {"SEQN": base + 3, "RIDAGEYR": 15, "RIAGENDR": 2, "RIDRETH1": 1, "DMDEDUC2": None,
                     "INDFMPIR": 1.0, "WTINT2YR": 300.0, "WTINT4YR": 150.0},
                    {"SEQN": base + 4, "RIDAGEYR": 70, "RIAGENDR": 2, "RIDRETH1": 4, "DMDEDUC2": 9,
                     "INDFMPIR": None, "WTINT2YR": 400.0, "WTINT4YR": 200.0},
                ]
                names = list(module.DEMO_VARIABLES)
                if year >= 2003:
                    names.remove("WTINT4YR")
                write_xport(inputs / f"DEMO{suffix}.xpt", names, demo)
                smq = [
                    {"SEQN": base + 1, "SMQ020": 1, "SMQ040": 1},
                    {"SEQN": base + 2, "SMQ020": 2, "SMQ040": None},
                    {"SEQN": base + 4, "SMQ020": 9, "SMQ040": None},
                ]
                write_xport(inputs / f"SMQ{suffix}.xpt", list(module.SMQ_VARIABLES), smq)
                mcq = [
                    {"SEQN": base + 1, "MCQ160B": 2, "MCQ160C": 2, "MCQ160E": 1, "MCQ160F": 2, "MCQ160G": 2, "MCQ220": 2},
                    {"SEQN": base + 2, "MCQ160B": 2, "MCQ160C": 2, "MCQ160E": 2, "MCQ160F": 2, "MCQ160G": 2, "MCQ220": 2},
                ]
                write_xport(inputs / f"MCQ{suffix}.xpt", list(module.MCQ_VARIABLES), mcq)
                lines = [
                    lmf_line(base + 1, 1, 1, "002", 30),
                    lmf_line(base + 2, 1, 0, None, 24),
                    lmf_line(base + 3, 2, None, None, None),
                    lmf_line(base + 4, 1, 0, None, 100),
                ]
                (inputs / module.lmf_name(year)).write_text("\n".join(lines) + "\n", encoding="ascii")
            built = root / "built"
            profile = module.build(inputs, built)
            self.assertEqual(profile["totals"]["kept"], 20)
            self.assertEqual(profile["totals"]["kept_current"], 10)
            self.assertEqual(profile["totals"]["kept_never"], 10)
            self.assertEqual(profile["totals"]["left_out_under_20"], 10)
            self.assertEqual(profile["totals"]["left_out_smoking_unknown"], 10)
            self.assertEqual(profile["totals"]["deaths"], 10)
            self.assertEqual(profile["totals"]["deaths_cancer"], 10)
            self.assertEqual(profile["totals"]["person_months"], 10 * (30 + 24))
            with gzip.open(built / module.CELLS_FILE, "rt", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            current = [row for row in rows if row["smoking"] == "current"]
            self.assertEqual([row["year"] for row in current], ["0", "1", "2"])
            self.assertEqual(current[0]["prior_disease"], "yes")
            self.assertEqual(current[0]["age_band"], "50-54")
            self.assertEqual(current[0]["education"], "some-college")
            self.assertEqual(current[0]["income_poverty"], "1.3-3.5")
            self.assertEqual([row["persons"] for row in current], ["10", "10", "10"])
            self.assertEqual([row["deaths"] for row in current], ["0", "0", "10"])
            self.assertEqual(current[2]["deaths_cancer"], "10")
            self.assertEqual(current[2]["person_months"], "60")
            # two 1999-2002 cycles at 50 x 2/10 and eight later cycles at 100 x 1/10
            self.assertEqual(current[0]["weighted_persons"], "100.00000")
            self.assertEqual(current[2]["weighted_deaths"], "100.00000")
            self.assertEqual(current[2]["weighted_person_months"], "600.00000")
            never = [row for row in rows if row["smoking"] == "never"]
            self.assertEqual([row["person_months"] for row in never], ["120", "120"])
            self.assertEqual(never[0]["prior_disease"], "no")
            self.assertEqual(module.compare(built, built), [])
            again = root / "again"
            module.build(inputs, again)
            self.assertEqual(module.compare(again, built), [])
            self.assertEqual((again / module.CELLS_FILE).read_bytes(), (built / module.CELLS_FILE).read_bytes())
            json.loads((built / module.PROFILE_FILE).read_text(encoding="utf-8"))

    def test_inventory_check(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            names = [name for name, _ in module.urls()]
            self.assertEqual(len(names), 40)
            for name in names:
                (root / name).write_bytes(name.encode("ascii"))
            inventory = {"files": [{"name": name, "bytes": None, "sha256": None} for name in names]}
            observed = module.check_files(root, inventory)
            self.assertEqual(len(observed), 40)
            inventory["files"][0]["bytes"] = 1
            with self.assertRaises(module.PinError):
                module.check_files(root, inventory)


if __name__ == "__main__":
    unittest.main()
