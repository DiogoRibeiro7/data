"""Link Current Population Survey months and count labour force transitions.

    python scripts/aggregate_cps_labour_flows.py --print-urls
    python scripts/aggregate_cps_labour_flows.py --check-files <dir> --inventory <json> --observed <json>
    python scripts/aggregate_cps_labour_flows.py --input-dir <dir> --output-dir <built> \
        [--compare datasets/<id>/derived]

The inputs are the Census Bureau's basic monthly CPS public-use files in CSV
form (US public domain), January 2024 to September 2026. October 2025 was not
collected because of the federal government shutdown, so there is no file for
it. The files are pinned by size and SHA-256 in an inventory and are not stored
here.

A household stays in the CPS for four months, leaves for eight and returns for
four more (month in sample 1 to 4, then 5 to 8). A person is identified by the
household identifiers HRHHID and HRHHID2 and the line number PULINENO, and is
linked from month t to month t + k when a record with the same identifiers and
the expected month in sample (one more for k = 1, three more for k = 3) is
found. A link is consistent when the sex is the same and the age moves by -1 to
+2 years (both ages at the top codes of 80 and 85 also count as consistent).

The universe is adult civilians (PRPERTYP 2) aged 16 and over in interviewed
households, with a labour force recode PEMLR of 1 to 7. Employed is PEMLR 1-2,
unemployed 3-4 and not in the labour force 5-7. Records whose identifiers occur
twice in one month are dropped.

No row per person is written. The outputs are counts of persons and sums of
weights by month, month in sample, sex and age band:

- monthly_flows.csv: consistent one-month links, by origin and destination
  state, with the duration of unemployment (PRUNEDUR) in bands for persons
  unemployed in the origin month;
- quarterly_flows.csv: consistent three-month links (month in sample 1 to 4
  and 5 to 8), the CPS analogue of quarter-on-quarter flows;
- four_month_paths.csv: persons linked consistently through all four months
  of a rotation block, by the sequence of their four states;
- stocks.csv: every eligible person, by state;
- linkage.csv: persons eligible for a link, found and consistent;
- cps_flows_profile.json: parameters, per-file diagnostics and totals.

Weights are summed exactly in units of 0.0001. The composite weight PWCMPWGT
is taken in the origin month and the longitudinal weight PWLGWGT in the
destination month. The script uses only the standard library.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any, NamedTuple

VERSION = "1.0 (2026-12-16)"
BASE = "https://www2.census.gov/programs-surveys/cps/datasets/{year}/basic/{name}"
FIRST = (2024, 1)
LAST = (2026, 9)
NOT_COLLECTED = ((2025, 10),)
MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")
COLUMNS = (
    "hrhhid",
    "hrhhid2",
    "pulineno",
    "hrmis",
    "hryear4",
    "hrmonth",
    "hrintsta",
    "prpertyp",
    "prtage",
    "pesex",
    "pemlr",
    "prunedur",
    "pwcmpwgt",
    "pwlgwgt",
)
STATE = {1: "E", 2: "E", 3: "U", 4: "U", 5: "N", 6: "N", 7: "N"}
SEX = {1: "M", 2: "F"}
SCALE = 10_000
CHUNK = 1 << 20
OUTPUTS = (
    "monthly_flows.csv",
    "quarterly_flows.csv",
    "four_month_paths.csv",
    "stocks.csv",
    "linkage.csv",
    "cps_flows_profile.json",
)


class PinError(RuntimeError):
    """A file does not match its pin."""


class Person(NamedTuple):
    mis: int
    sex: str
    age: int
    state: str
    duration: str
    w_composite: int
    w_longitudinal: int


Month = tuple[int, int]


def calendar() -> list[Month]:
    out: list[Month] = []
    year, month = FIRST
    while (year, month) <= LAST:
        out.append((year, month))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return out


def shift(when: Month, k: int) -> Month:
    index = when[0] * 12 + when[1] - 1 + k
    return index // 12, index % 12 + 1


def label(when: Month) -> str:
    return f"{when[0]:04d}-{when[1]:02d}"


def file_name(when: Month) -> str:
    return f"{MONTHS[when[1] - 1]}{when[0] % 100:02d}pub.csv"


def collected() -> list[Month]:
    return [m for m in calendar() if m not in NOT_COLLECTED]


def urls() -> list[tuple[str, str]]:
    return [(file_name(m), BASE.format(year=m[0], name=file_name(m))) for m in collected()]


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


def age_band(age: int) -> str:
    if age < 20:
        return "16-19"
    if age < 25:
        return "20-24"
    if age < 55:
        return "25-54"
    if age < 65:
        return "55-64"
    if age < 75:
        return "65-74"
    return "75+"


def duration_band(weeks: int | None) -> str:
    if weeks is None or weeks < 0:
        return "unknown"
    if weeks < 5:
        return "00-04"
    if weeks < 15:
        return "05-14"
    if weeks < 27:
        return "15-26"
    if weeks < 53:
        return "27-52"
    return "53+"


def integer(value: str | None) -> int | None:
    if value is None:
        return None
    text = value.strip()
    if not text:
        return None
    try:
        return int(float(text)) if "." in text else int(text)
    except ValueError:
        return None


def weight(value: str | None, stored_scaled: bool) -> int:
    """A weight in units of 0.0001; files store either the scaled value or the raw integer."""
    if value is None or not value.strip():
        return 0
    text = value.strip()
    amount = round(float(text) * SCALE) if stored_scaled else int(float(text))
    return max(amount, 0)


class MonthFile(NamedTuple):
    people: dict[tuple[str, str, int], Person]
    diagnostics: dict[str, Any]


def read_month(path: Path, when: Month) -> MonthFile:
    """Read one public-use file, keeping the eligible adults of interviewed households."""
    raw: list[dict[str, str]] = []
    with path.open(newline="", encoding="latin-1") as handle:
        reader = csv.reader(handle)
        header = [name.strip().lower() for name in next(reader)]
        index = {name: header.index(name) for name in COLUMNS if name in header}
        missing = [name for name in COLUMNS if name not in index]
        if missing:
            raise ValueError(f"{path.name}: missing columns {missing}")
        for row in reader:
            if row:
                raw.append({name: row[i] for name, i in index.items()})
    stored_scaled = any("." in row["pwcmpwgt"] or "." in row["pwlgwgt"] for row in raw)
    counts: Counter[str] = Counter()
    people: dict[tuple[str, str, int], Person] = {}
    duplicates: set[tuple[str, str, int]] = set()
    for row in raw:
        counts["records"] += 1
        if (integer(row["hryear4"]), integer(row["hrmonth"])) != when:
            counts["other_month"] += 1
            continue
        if integer(row["hrintsta"]) != 1:
            counts["not_interviewed"] += 1
            continue
        if integer(row["prpertyp"]) != 2:
            counts["not_adult_civilian"] += 1
            continue
        age, sex, status, mis = (integer(row[c]) for c in ("prtage", "pesex", "pemlr", "hrmis"))
        if age is None or age < 16 or sex not in SEX or status not in STATE or mis is None or not 1 <= mis <= 8:
            counts["out_of_universe"] += 1
            continue
        household, part2, line = integer(row["hrhhid"]), integer(row["hrhhid2"]), integer(row["pulineno"])
        if household is None or part2 is None or line is None:
            counts["no_identifier"] += 1
            continue
        key = (str(household), str(part2), line)
        state = STATE[status]
        duration = duration_band(integer(row["prunedur"])) if state == "U" else "-"
        person = Person(
            mis=mis,
            sex=SEX[sex],
            age=age,
            state=state,
            duration=duration,
            w_composite=weight(row["pwcmpwgt"], stored_scaled),
            w_longitudinal=weight(row["pwlgwgt"], stored_scaled),
        )
        if key in people or key in duplicates:
            duplicates.add(key)
            people.pop(key, None)
            continue
        people[key] = person
    counts["duplicate_identifiers"] = len(duplicates)
    counts["eligible"] = len(people)
    if counts["other_month"] > counts["records"] // 2:
        raise ValueError(f"{path.name}: most records are not dated {label(when)}")
    diagnostics = {
        "file": path.name,
        "month": label(when),
        "weights": "stored with decimals" if stored_scaled else "four implied decimals",
        **dict(sorted(counts.items())),
    }
    return MonthFile(people, diagnostics)


def consistent(first: Person, later: Person) -> bool:
    if first.sex != later.sex:
        return False
    if first.age >= 80 and later.age >= 80:
        return True
    return -1 <= later.age - first.age <= 2


class Tables:
    def __init__(self) -> None:
        self.monthly: dict[tuple[Any, ...], list[int]] = defaultdict(lambda: [0, 0, 0])
        self.quarterly: dict[tuple[Any, ...], list[int]] = defaultdict(lambda: [0, 0])
        self.paths: dict[tuple[Any, ...], list[int]] = defaultdict(lambda: [0, 0])
        self.stocks: dict[tuple[Any, ...], list[int]] = defaultdict(lambda: [0, 0])
        self.linkage: dict[tuple[Any, ...], list[int]] = defaultdict(lambda: [0, 0, 0])

    def add_stocks(self, when: Month, people: Mapping[tuple[str, str, int], Person]) -> None:
        for person in people.values():
            cell = self.stocks[(label(when), person.mis, person.sex, age_band(person.age), person.state)]
            cell[0] += 1
            cell[1] += person.w_composite

    def link(
        self,
        when: Month,
        origin: Mapping[tuple[str, str, int], Person],
        later: Mapping[tuple[str, str, int], Person],
        k: int,
    ) -> None:
        for key, first in origin.items():
            if k == 1 and first.mis in (4, 8):
                continue
            if k == 3 and first.mis not in (1, 5):
                continue
            counts = self.linkage[(label(when), k, first.mis)]
            counts[0] += 1
            other = later.get(key)
            if other is None or other.mis != first.mis + k:
                continue
            counts[1] += 1
            if not consistent(first, other):
                continue
            counts[2] += 1
            band = age_band(first.age)
            if k == 1:
                cell = self.monthly[(label(when), first.mis, first.sex, band, first.state, first.duration, other.state)]
                cell[0] += 1
                cell[1] += first.w_composite
                cell[2] += other.w_longitudinal
            else:
                cell = self.quarterly[(label(when), first.mis, first.sex, band, first.state, other.state)]
                cell[0] += 1
                cell[1] += first.w_composite

    def add_paths(self, when: Month, block: Sequence[Mapping[tuple[str, str, int], Person]]) -> None:
        for key, first in block[0].items():
            if first.mis not in (1, 5):
                continue
            chain = [first]
            for step, month in enumerate(block[1:], start=1):
                other = month.get(key)
                if other is None or other.mis != first.mis + step or not consistent(chain[-1], other):
                    break
                chain.append(other)
            if len(chain) != 4 or not consistent(first, chain[-1]):
                continue
            path = "".join(person.state for person in chain)
            cell = self.paths[(label(when), first.mis, first.sex, age_band(first.age), path)]
            cell[0] += 1
            cell[1] += first.w_composite


def amount(units: int) -> str:
    return f"{units // SCALE}.{units % SCALE:04d}"


def write(path: Path, header: Sequence[str], body: Iterator[Sequence[Any]]) -> int:
    count = 0
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        for row in body:
            writer.writerow(row)
            count += 1
    return count


def write_json(path: Path, document: Any) -> None:
    path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def build(input_dir: Path, output_dir: Path) -> dict[str, Any]:
    tables = Tables()
    window: dict[Month, dict[tuple[str, str, int], Person]] = {}
    diagnostics = []
    for when in collected():
        month = read_month(input_dir / file_name(when), when)
        diagnostics.append(month.diagnostics)
        window[when] = month.people
        tables.add_stocks(when, month.people)
        for k in (1, 3):
            origin = window.get(shift(when, -k))
            if origin is not None:
                tables.link(shift(when, -k), origin, month.people, k)
        start = shift(when, -3)
        block = [window.get(shift(start, step)) for step in range(4)]
        if all(part is not None for part in block):
            tables.add_paths(start, [part for part in block if part is not None])
        for old in [m for m in window if m <= shift(when, -3)]:
            del window[old]

    output_dir.mkdir(parents=True, exist_ok=True)
    row_counts = {
        "monthly_flows.csv": write(
            output_dir / "monthly_flows.csv",
            (
                "month",
                "mis",
                "sex",
                "age_band",
                "from_state",
                "u_duration",
                "to_state",
                "persons",
                "weight_composite",
                "weight_longitudinal",
            ),
            ((*key, n, amount(a), amount(b)) for key, (n, a, b) in sorted(tables.monthly.items())),
        ),
        "quarterly_flows.csv": write(
            output_dir / "quarterly_flows.csv",
            ("month", "mis", "sex", "age_band", "from_state", "to_state", "persons", "weight_composite"),
            ((*key, n, amount(a)) for key, (n, a) in sorted(tables.quarterly.items())),
        ),
        "four_month_paths.csv": write(
            output_dir / "four_month_paths.csv",
            ("month", "mis", "sex", "age_band", "path", "persons", "weight_composite"),
            ((*key, n, amount(a)) for key, (n, a) in sorted(tables.paths.items())),
        ),
        "stocks.csv": write(
            output_dir / "stocks.csv",
            ("month", "mis", "sex", "age_band", "state", "persons", "weight_composite"),
            ((*key, n, amount(a)) for key, (n, a) in sorted(tables.stocks.items())),
        ),
        "linkage.csv": write(
            output_dir / "linkage.csv",
            ("month", "lag", "mis", "eligible", "found", "consistent"),
            ((*key, *values) for key, values in sorted(tables.linkage.items())),
        ),
    }
    totals = {
        "eligible_person_months": sum(v[0] for v in tables.stocks.values()),
        "monthly_links": sum(v[0] for v in tables.monthly.values()),
        "quarterly_links": sum(v[0] for v in tables.quarterly.values()),
        "four_month_paths": sum(v[0] for v in tables.paths.values()),
        "monthly_eligible": sum(v[0] for k, v in tables.linkage.items() if k[1] == 1),
        "monthly_found": sum(v[1] for k, v in tables.linkage.items() if k[1] == 1),
        "quarterly_eligible": sum(v[0] for k, v in tables.linkage.items() if k[1] == 3),
        "quarterly_found": sum(v[1] for k, v in tables.linkage.items() if k[1] == 3),
    }
    profile = {
        "version": VERSION,
        "source": "US Census Bureau, Current Population Survey basic monthly public-use files (CSV)",
        "first_month": label(FIRST),
        "last_month": label(LAST),
        "not_collected": [label(m) for m in NOT_COLLECTED],
        "universe": "adult civilians (PRPERTYP 2) aged 16 and over in interviewed households, PEMLR 1-7",
        "states": {"E": "PEMLR 1-2", "U": "PEMLR 3-4", "N": "PEMLR 5-7"},
        "consistency": "same PESEX and a change in PRTAGE of -1 to +2 years, or both ages 80 or over",
        "files": diagnostics,
        "row_counts": row_counts,
        "totals": totals,
    }
    write_json(output_dir / "cps_flows_profile.json", profile)
    return profile


def compare(built: Path, stored: Path) -> list[str]:
    differences = []
    for name in OUTPUTS:
        if not (stored / name).exists():
            differences.append(f"{name}: not stored")
        elif (built / name).read_bytes() != (stored / name).read_bytes():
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
