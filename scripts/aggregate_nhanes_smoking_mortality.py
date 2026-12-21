"""Reduce NHANES 1999-2018 and its linked mortality to person-year cells by smoking status.

    python scripts/aggregate_nhanes_smoking_mortality.py --print-urls
    python scripts/aggregate_nhanes_smoking_mortality.py --check-files <dir> --inventory <json> --observed <json>
    python scripts/aggregate_nhanes_smoking_mortality.py --input-dir <dir> --output-dir <built> \
        [--compare datasets/<id>/derived]

The inputs are, for each of the ten two-year cycles of the continuous National
Health and Nutrition Examination Survey from 1999-2000 to 2017-2018, the
public-use demographics (DEMO), smoking (SMQ) and medical conditions (MCQ)
files in SAS transport format, and the National Center for Health Statistics'
2019 public-use linked mortality file for the cycle, which follows adult
participants to death or to 31 December 2019. They are US federal works,
pinned by size and SHA-256 in an inventory, and are not stored here.

The universe is participants aged 20 and over at the interview who are
eligible for mortality follow-up (ELIGSTAT 1) and whose smoking status is
known. Smoking status: never (SMQ020 2, fewer than 100 cigarettes in life),
former (SMQ020 1 and SMQ040 3, not smoking now) and current (SMQ020 1 and
SMQ040 1 or 2, every day or some days).

Each person is classified at the interview by smoking status, five-year age
band (80 and over in one band, the top code since 2007), sex, race and Hispanic
origin (RIDRETH1), education (DMDEDUC2), the ratio of family income to the
poverty threshold (INDFMPIR, below 1.3, 1.3 to below 3.5, 3.5 and over) and
prior disease (ever told of congestive heart failure, coronary heart disease,
a heart attack, a stroke, emphysema or cancer: MCQ160B, C, E, F, G and MCQ220).
Missing education, income or prior disease is a category of its own.

Follow-up runs from the interview (PERMTH_INT, months). Year k of follow-up
covers months 12k to 12(k + 1). A person who dies or is censored at month m
contributes to years 0 to (m - 1) // 12 (year 0 when m is 0), with 12 months in
each full year and the remainder in the last.

No row per person is written. The outputs are:

- person_years.csv.gz: by cell and year of follow-up, persons followed into the
  year, deaths in it (all causes and the leading causes heart disease, cancer
  and chronic lower respiratory disease, UCOD_LEADING 001, 002 and 003),
  person-months, and the same sums weighted by the pooled 1999-2018 interview
  weight (WTINT4YR x 2/10 for 1999-2002, WTINT2YR x 1/10 for 2003-2018, as
  the NHANES analytic guidelines prescribe for combining cycles);
- nhanes_smoking_mortality_profile.json: parameters, the records read and
  kept in each cycle with the reasons for leaving persons out, and totals.

Weights are rounded to 0.0001 and summed exactly in units of 0.00001. The
script uses only the standard library, including a reader for SAS transport
(XPORT version 5) files.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import struct
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

VERSION = "1.0 (2026-12-21)"
NHANES = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{year}/DataFiles/{name}"
LMF = "https://ftp.cdc.gov/pub/Health_Statistics/NCHS/datalinkage/linked_mortality/{name}"
CYCLES: tuple[tuple[int, str], ...] = (
    (1999, ""),
    (2001, "_B"),
    (2003, "_C"),
    (2005, "_D"),
    (2007, "_E"),
    (2009, "_F"),
    (2011, "_G"),
    (2013, "_H"),
    (2015, "_I"),
    (2017, "_J"),
)
COMPONENTS = ("DEMO", "SMQ", "MCQ")
DEMO_VARIABLES = ("SEQN", "RIDAGEYR", "RIAGENDR", "RIDRETH1", "DMDEDUC2", "INDFMPIR", "WTINT2YR", "WTINT4YR")
SMQ_VARIABLES = ("SEQN", "SMQ020", "SMQ040")
DISEASE_VARIABLES = ("MCQ160B", "MCQ160C", "MCQ160E", "MCQ160F", "MCQ160G", "MCQ220")
MCQ_VARIABLES = ("SEQN", *DISEASE_VARIABLES)
MINIMUM_AGE = 20
CAUSES = (("001", "deaths_heart"), ("002", "deaths_cancer"), ("003", "deaths_respiratory"))
CELL = ("smoking", "age_band", "sex", "race_ethnicity", "education", "income_poverty", "prior_disease")
HEADER = (
    *CELL,
    "year",
    "persons",
    "deaths",
    "deaths_heart",
    "deaths_cancer",
    "deaths_respiratory",
    "person_months",
    "weighted_persons",
    "weighted_deaths",
    "weighted_person_months",
)
CELLS_FILE = "person_years.csv.gz"
PROFILE_FILE = "nhanes_smoking_mortality_profile.json"
OUTPUTS = (CELLS_FILE, PROFILE_FILE)
CHUNK = 1 << 20
WEIGHT_UNITS = 100_000


class PinError(ValueError):
    """A downloaded file does not match its pins."""


class XportError(ValueError):
    """A file is not a single-member SAS transport (XPORT version 5) file."""


def cycle_label(year: int) -> str:
    return f"{year}-{year + 1}"


def lmf_name(year: int) -> str:
    return f"NHANES_{year}_{year + 1}_MORT_2019_PUBLIC.dat"


def urls() -> list[tuple[str, str]]:
    found = []
    for year, suffix in CYCLES:
        for component in COMPONENTS:
            name = f"{component}{suffix}.xpt"
            found.append((name, NHANES.format(year=year, name=name)))
        found.append((lmf_name(year), LMF.format(name=lmf_name(year))))
    return found


def digests(path: Path) -> dict[str, Any]:
    sha256 = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        while block := handle.read(CHUNK):
            sha256.update(block)
            size += len(block)
    return {"bytes": size, "sha256": sha256.hexdigest()}


def check_files(directory: Path, inventory: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Check every file against its pins in the inventory; return what was observed."""
    observed = []
    pins = {entry["name"]: entry for entry in inventory["files"]}
    expected = [name for name, _ in urls()]
    if sorted(pins) != sorted(expected):
        raise PinError("the inventory does not list the expected files")
    for name in expected:
        seen = digests(directory / name)
        for key in ("bytes", "sha256"):
            pinned = pins[name].get(key)
            if pinned is not None and pinned != seen[key]:
                raise PinError(f"{name}: {key} {seen[key]}, pinned {pinned}")
        observed.append({"name": name, **seen})
    return observed


# SAS transport (XPORT version 5) ----------------------------------------------------------

RECORD = 80
LIBRARY = b"HEADER RECORD*******LIBRARY HEADER RECORD!!!!!!!"
MEMBER = b"HEADER RECORD*******MEMBER  HEADER RECORD!!!!!!!"
NAMESTR = b"HEADER RECORD*******NAMESTR HEADER RECORD!!!!!!!"
OBSERVATIONS = b"HEADER RECORD*******OBS     HEADER RECORD!!!!!!!"
MISSING_CODES = frozenset(b"._ABCDEFGHIJKLMNOPQRSTUVWXYZ")


def ibm_to_float(raw: bytes) -> float | None:
    """Decode an IBM hexadecimal floating-point number (1 to 8 bytes); None if missing."""
    raw = raw.ljust(8, b"\x00")
    if raw[0] in MISSING_CODES and not any(raw[1:]):
        return None
    mantissa = int.from_bytes(raw[1:], "big")
    if mantissa == 0:
        return 0.0
    exponent = (raw[0] & 0x7F) - 64
    value = math.ldexp(mantissa, 4 * exponent - 56)
    return -value if raw[0] & 0x80 else value


def read_xport(path: Path, wanted: Sequence[str]) -> tuple[list[dict[str, Any]], list[str]]:
    """Read the wanted variables of a single-member XPORT v5 file.

    Returns the rows (variables absent from the file are None) and the names of
    the wanted variables that the file holds.
    """
    data = path.read_bytes()
    if not data.startswith(LIBRARY):
        raise XportError(f"{path.name}: no library header record")
    if data.count(MEMBER) != 1:
        raise XportError(f"{path.name}: not exactly one member")
    member = data.index(MEMBER)
    size = int(data[member + 74 : member + 78])
    if size not in (136, 140):
        raise XportError(f"{path.name}: namestr length {size}")
    header = data.index(NAMESTR)
    count = int(data[header + 54 : header + 58])
    start = header + RECORD
    variables: dict[str, tuple[int, int, int]] = {}
    for index in range(count):
        entry = data[start + index * size : start + (index + 1) * size]
        kind, _, length = struct.unpack(">hhh", entry[:6])
        name = entry[8:16].decode("ascii").strip().upper()
        (position,) = struct.unpack(">i", entry[84:88])
        variables[name] = (kind, length, position)
    names_end = start + count * size
    names_end += (-names_end) % RECORD
    if data[names_end : names_end + len(OBSERVATIONS)] != OBSERVATIONS:
        raise XportError(f"{path.name}: no observation header after the namestr records")
    body = data[names_end + RECORD :]
    width = max(position + length for _, length, position in variables.values())
    total = len(body) // width
    while total and body[(total - 1) * width : total * width] == b" " * width:
        total -= 1
    present = [name for name in wanted if name in variables]
    rows = []
    for index in range(total):
        record = body[index * width : (index + 1) * width]
        row: dict[str, Any] = {name: None for name in wanted}
        for name in present:
            kind, length, position = variables[name]
            raw = record[position : position + length]
            if kind == 1:
                row[name] = ibm_to_float(raw)
            else:
                row[name] = raw.decode("latin-1").rstrip()
        rows.append(row)
    return rows, present


# Linked mortality -------------------------------------------------------------------------


def field(line: str, first: int, last: int) -> int | None:
    """Columns first to last (1-based, inclusive) as an integer; None if blank or '.'."""
    text = line[first - 1 : last].strip()
    if not text or text == ".":
        return None
    return int(text)


def read_lmf(path: Path) -> dict[int, dict[str, Any]]:
    """Read the public-use linked mortality file (layout of NCHS's read-in programs)."""
    persons: dict[int, dict[str, Any]] = {}
    for line in path.read_text(encoding="ascii").splitlines():
        if not line.strip():
            continue
        seqn = field(line, 1, 6)
        if seqn is None:
            raise ValueError(f"{path.name}: a record without SEQN")
        cause = line[16:19].strip()
        persons[seqn] = {
            "eligstat": field(line, 15, 15),
            "mortstat": field(line, 16, 16),
            "ucod_leading": cause if cause and cause != "." else None,
            "permth_int": field(line, 43, 45),
        }
    return persons


# Classification ---------------------------------------------------------------------------


def as_int(value: float | None) -> int | None:
    return None if value is None else int(round(value))


def age_band(age: int) -> str:
    if age >= 80:
        return "80+"
    low = age - age % 5
    return f"{low}-{low + 4}"


def sex(code: int | None) -> str | None:
    return {1: "male", 2: "female"}.get(code) if code is not None else None


def race_ethnicity(code: int | None) -> str:
    return {
        1: "hispanic",
        2: "hispanic",
        3: "non-hispanic-white",
        4: "non-hispanic-black",
        5: "other",
    }.get(code if code is not None else -1, "unknown")


def education(code: int | None) -> str:
    return {
        1: "less-than-high-school",
        2: "less-than-high-school",
        3: "high-school",
        4: "some-college",
        5: "college-graduate",
    }.get(code if code is not None else -1, "unknown")


def income_poverty(ratio: float | None) -> str:
    if ratio is None:
        return "unknown"
    value = round(ratio, 2)
    if value < 1.3:
        return "below-1.3"
    if value < 3.5:
        return "1.3-3.5"
    return "3.5-plus"


def smoking(ever: int | None, now: int | None) -> str | None:
    if ever == 2:
        return "never"
    if ever == 1 and now in (1, 2):
        return "current"
    if ever == 1 and now == 3:
        return "former"
    return None


def prior_disease(answers: Iterable[int | None]) -> str:
    values = list(answers)
    if any(value == 1 for value in values):
        return "yes"
    if values and all(value == 2 for value in values):
        return "no"
    return "unknown"


def weight_units(year: int, demo: Mapping[str, Any]) -> int | None:
    """Pooled 1999-2018 interview weight in units of 0.00001."""
    if year < 2003:
        raw, factor = demo["WTINT4YR"], 2
    else:
        raw, factor = demo["WTINT2YR"], 1
    if raw is None:
        return None
    return int(round(raw * 10_000)) * factor


def follow_up(months: int) -> list[int]:
    """Person-months in each year of follow-up for a person followed for `months` months."""
    last = 0 if months == 0 else (months - 1) // 12
    return [12 if year < last else months - 12 * year for year in range(last + 1)]


# Build -------------------------------------------------------------------------------------


def amount(units: int) -> str:
    sign = "-" if units < 0 else ""
    units = abs(units)
    return f"{sign}{units // WEIGHT_UNITS}.{units % WEIGHT_UNITS:05d}"


def write_gzip_csv(path: Path, header: Sequence[str], rows: Iterable[Sequence[Any]]) -> int:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    count = 0
    for row in rows:
        writer.writerow(row)
        count += 1
    with path.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as handle:
        handle.write(buffer.getvalue().encode("utf-8"))
    return count


def write_json(path: Path, document: Any) -> None:
    path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def build(input_dir: Path, output_dir: Path) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=False)
    sums: dict[tuple[Any, ...], list[int]] = defaultdict(lambda: [0] * 9)
    cycles: dict[str, Any] = {}
    totals: Counter[str] = Counter()
    for year, suffix in CYCLES:
        label = cycle_label(year)
        demo_rows, demo_present = read_xport(input_dir / f"DEMO{suffix}.xpt", DEMO_VARIABLES)
        smq_rows, smq_present = read_xport(input_dir / f"SMQ{suffix}.xpt", SMQ_VARIABLES)
        mcq_rows, mcq_present = read_xport(input_dir / f"MCQ{suffix}.xpt", MCQ_VARIABLES)
        lmf = read_lmf(input_dir / lmf_name(year))
        smq = {as_int(row["SEQN"]): row for row in smq_rows}
        mcq = {as_int(row["SEQN"]): row for row in mcq_rows}
        diseases = [name for name in DISEASE_VARIABLES if name in mcq_present]
        counts: Counter[str] = Counter()
        counts["demographics_records"] = len(demo_rows)
        counts["smoking_records"] = len(smq_rows)
        counts["conditions_records"] = len(mcq_rows)
        counts["mortality_records"] = len(lmf)
        for demo in demo_rows:
            seqn = as_int(demo["SEQN"])
            age = as_int(demo["RIDAGEYR"])
            if seqn is None or age is None or age < MINIMUM_AGE:
                counts["left_out_under_20"] += 1
                continue
            counts["aged_20_and_over"] += 1
            link = lmf.get(seqn)
            if link is None or link["eligstat"] != 1:
                counts["left_out_not_eligible_for_follow_up"] += 1
                continue
            if link["mortstat"] not in (0, 1) or link["permth_int"] is None:
                counts["left_out_no_follow_up_time"] += 1
                continue
            answers = smq.get(seqn, {})
            status = smoking(as_int(answers.get("SMQ020")), as_int(answers.get("SMQ040")))
            if status is None:
                counts["left_out_smoking_unknown"] += 1
                continue
            gender = sex(as_int(demo["RIAGENDR"]))
            if gender is None:
                counts["left_out_sex_unknown"] += 1
                continue
            units = weight_units(year, demo)
            if units is None:
                counts["left_out_no_interview_weight"] += 1
                continue
            conditions = mcq.get(seqn, {})
            key = (
                status,
                age_band(age),
                gender,
                race_ethnicity(as_int(demo["RIDRETH1"])),
                education(as_int(demo["DMDEDUC2"])),
                income_poverty(demo["INDFMPIR"]),
                prior_disease(as_int(conditions.get(name)) for name in diseases),
            )
            months = link["permth_int"]
            died = link["mortstat"] == 1
            cause = link["ucod_leading"]
            years = follow_up(months)
            for index, person_months in enumerate(years):
                cell = sums[(*key, index)]
                last = index == len(years) - 1
                death = 1 if died and last else 0
                cell[0] += 1
                cell[1] += death
                for column, (code, _) in enumerate(CAUSES, start=2):
                    cell[column] += 1 if death and cause == code else 0
                cell[5] += person_months
                cell[6] += units
                cell[7] += units * death
                cell[8] += units * person_months
            counts["kept"] += 1
            counts[f"kept_{status}"] += 1
            counts["deaths"] += 1 if died else 0
            counts["person_months"] += months
            for code, column in CAUSES:
                counts[column] += 1 if died and cause == code else 0
        cycles[label] = {
            "files": {
                "demographics": f"DEMO{suffix}.xpt",
                "smoking": f"SMQ{suffix}.xpt",
                "conditions": f"MCQ{suffix}.xpt",
                "mortality": lmf_name(year),
            },
            "variables_found": {
                "demographics": demo_present,
                "smoking": smq_present,
                "conditions": mcq_present,
            },
            "weight": "WTINT4YR x 2/10" if year < 2003 else "WTINT2YR x 1/10",
            "counts": dict(sorted(counts.items())),
        }
        totals.update(counts)

    def rows() -> Iterable[list[Any]]:
        for key in sorted(sums):
            persons, deaths, heart, cancer, respiratory, months, weighted, weighted_deaths, weighted_months = sums[key]
            yield [
                *key,
                persons,
                deaths,
                heart,
                cancer,
                respiratory,
                months,
                amount(weighted),
                amount(weighted_deaths),
                amount(weighted_months),
            ]

    row_count = write_gzip_csv(output_dir / CELLS_FILE, HEADER, rows())
    baseline_cells = len({key[:-1] for key in sums})
    profile = {
        "version": VERSION,
        "parameters": {
            "cycles": [cycle_label(year) for year, _ in CYCLES],
            "minimum_age": MINIMUM_AGE,
            "follow_up": "PERMTH_INT, months from the interview to death or 31 December 2019; year k covers months 12k to 12(k+1)",
            "smoking": {
                "never": "SMQ020 = 2",
                "former": "SMQ020 = 1 and SMQ040 = 3",
                "current": "SMQ020 = 1 and SMQ040 in (1, 2)",
            },
            "age_band": "five-year bands from 20-24 to 75-79, then 80+ (RIDAGEYR)",
            "race_ethnicity": "RIDRETH1: 1-2 hispanic, 3 non-hispanic-white, 4 non-hispanic-black, 5 other",
            "education": "DMDEDUC2: 1-2 less-than-high-school, 3 high-school, 4 some-college, 5 college-graduate, other unknown",
            "income_poverty": "INDFMPIR rounded to 0.01: below 1.3, 1.3 to below 3.5, 3.5 and over, missing unknown",
            "prior_disease": "yes if any of "
            + ", ".join(DISEASE_VARIABLES)
            + " is 1, no if all asked are 2, otherwise unknown",
            "causes": {column: f"UCOD_LEADING {code}" for code, column in CAUSES},
            "weight": "pooled 1999-2018 interview weight: WTINT4YR x 2/10 for 1999-2002, WTINT2YR x 1/10 for 2003-2018, rounded to 0.0001 before scaling",
        },
        "cycles": cycles,
        "totals": dict(sorted(totals.items())),
        "outputs": {CELLS_FILE: {"rows": row_count, "baseline_cells": baseline_cells, "columns": list(HEADER)}},
    }
    write_json(output_dir / PROFILE_FILE, profile)
    return profile


def content(path: Path) -> bytes:
    data = path.read_bytes()
    return gzip.decompress(data) if path.suffix == ".gz" else data


def compare(built: Path, stored: Path) -> list[str]:
    differences = []
    for name in OUTPUTS:
        if not (stored / name).exists():
            differences.append(f"{name}: not stored")
        elif content(built / name) != content(stored / name):
            differences.append(f"{name}: differs")
    return differences


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--print-urls", action="store_true")
    parser.add_argument("--check-files", type=Path)
    parser.add_argument("--inventory", type=Path)
    parser.add_argument("--observed", type=Path)
    parser.add_argument("--input-dir", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args(argv)
    if args.print_urls:
        for name, url in urls():
            print(name, url)
        return 0
    if args.check_files:
        if args.inventory is None or args.observed is None:
            parser.error("--check-files needs --inventory and --observed")
        observed = check_files(args.check_files, json.loads(args.inventory.read_text(encoding="utf-8")))
        write_json(args.observed, {"files": observed})
        print(f"{len(observed)} files match their pins")
        return 0
    if args.input_dir is None or args.output_dir is None:
        parser.error("--input-dir and --output-dir are required")
    profile = build(args.input_dir, args.output_dir)
    print(json.dumps(profile["totals"], indent=2))
    if args.compare is not None and args.compare.exists():
        differences = compare(args.output_dir, args.compare)
        if differences:
            print("\n".join(differences), file=sys.stderr)
            return 1
        print("built files match the stored files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
