"""Build a column-reduced extract of the solar units in a Marktstammdatenregister full export (Bundesnetzagentur).

    python scripts/extract_mastr_solar_units.py --zip Gesamtdatenexport_20261001_26.1.zip \
        --output datasets/<id>/derived --raw datasets/<id>/raw [--url <download URL>] [--expect-sha256 <hash>]

The Bundesnetzagentur publishes the whole register every day and, on the first day of each quarter, a
"Stichtag" export with a fixed address. The export is one zip of about 3.2 GB (440 XML files in UTF-16,
about 70 minutes to download from a GitHub runner), too large for this repository. The solar units are in
the members ``EinheitenSolar_<n>.xml``. This script reads only those, keeps fourteen fields of every unit and
writes one gzipped CSV per federal state (``solar_units_land_<nn>.csv.gz``, the first two digits of the
municipality key, ``xx`` when the key is missing), plus ``manifest.json``.

What is kept, with the code values exactly as published (the labels are in ``raw/Katalogwerte.xml``, copied
byte for byte from the same export, and in the manifest):

* ``ags``, the eight-digit municipality key (Gemeindeschluessel);
* the months (YYYY-MM) of commissioning, planned commissioning, registration and permanent closure;
* operating status, kind of installation (ground-mounted, on a building, other, plug-in), use of the building,
  feed-in type (full or partial, i.e. with self-consumption);
* net and gross capacity and the inverter's active power, in kW, as published;
* whether a storage unit is registered at the same place, and whether the unit was absent from the units migrated
  from the registers that preceded the Marktstammdatenregister in 2019.

What is not kept: unit and operator numbers, names, street, house number, postcode, place name, coordinates and
every other field. Dates are cut to the month. Units are written in the order of the export (members in numeric
order, units in file order), and the gzip header is fixed, so the same zip gives the same bytes.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

SOURCE_PAGE = "https://www.marktstammdatenregister.de/MaStR/Datendownload"
LICENCE = "Datenlizenz Deutschland - Namensnennung - Version 2.0 (dl-de/by-2-0)"
ATTRIBUTION = "Bundesnetzagentur, Marktstammdatenregister"

# Output column -> (XML tag, kind). "month" cuts YYYY-MM-DD to YYYY-MM.
FIELDS: dict[str, tuple[str, str]] = {
    "ags": ("Gemeindeschluessel", "text"),
    "commissioned": ("Inbetriebnahmedatum", "month"),
    "planned": ("GeplantesInbetriebnahmedatum", "month"),
    "registered": ("Registrierungsdatum", "month"),
    "closed": ("DatumEndgueltigeStilllegung", "month"),
    "status": ("EinheitBetriebsstatus", "code"),
    "kind": ("ArtDerSolaranlage", "code"),
    "use": ("Nutzungsbereich", "code"),
    "feed_in": ("Einspeisungsart", "code"),
    "kw_net": ("Nettonennleistung", "number"),
    "kw_gross": ("Bruttoleistung", "number"),
    "kw_inverter": ("ZugeordneteWirkleistungWechselrichter", "number"),
    "storage_on_site": ("SpeicherAmGleichenOrt", "flag"),
    "not_migrated": ("NichtVorhandenInMigriertenEinheiten", "flag"),
}
COLUMNS = list(FIELDS)
CODE_COLUMNS = [c for c, (_, kind) in FIELDS.items() if kind == "code"]
SOLAR_MEMBER = re.compile(r"^EinheitenSolar_(\d+)\.xml$")
CATALOGUE_MEMBERS = ("Katalogwerte.xml", "Katalogkategorien.xml")
MONTH = re.compile(r"^(\d{4})-(\d{2})-\d{2}")
NUMBER = re.compile(r"^-?\d+(\.\d+)?$")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def clean(value: str | None, kind: str) -> str:
    """One field as written to the extract: a month, a code, a number or a flag; empty when absent or malformed."""
    if value is None:
        return ""
    value = value.strip()
    if kind == "month":
        m = MONTH.match(value)
        return f"{m.group(1)}-{m.group(2)}" if m else ""
    if kind == "number":
        return value if NUMBER.match(value) else ""
    if kind == "flag":
        return value if value in ("0", "1") else ""
    if kind == "code":
        return value if value.isdigit() else ""
    return value if re.fullmatch(r"\d{8}", value) else ""


def land_of(ags: str) -> str:
    return ags[:2] if ags else "xx"


def solar_members(z: zipfile.ZipFile) -> list[zipfile.ZipInfo]:
    found = [(int(m.group(1)), info) for info in z.infolist() if (m := SOLAR_MEMBER.match(info.filename))]
    return [info for _, info in sorted(found, key=lambda pair: pair[0])]


def catalogue(z: zipfile.ZipFile) -> tuple[dict[str, tuple[str, str]], dict[str, str]]:
    """Code -> (label, category id) from Katalogwerte.xml, category id -> name from Katalogkategorien.xml."""
    values: dict[str, tuple[str, str]] = {}
    with z.open("Katalogwerte.xml") as fh:
        for _, el in ET.iterparse(fh):
            if el.tag == "Katalogwert":
                values[el.findtext("Id") or ""] = (el.findtext("Wert") or "", el.findtext("KatalogKategorieId") or "")
                el.clear()
    names: dict[str, str] = {}
    with z.open("Katalogkategorien.xml") as fh:
        for _, el in ET.iterparse(fh):
            if el.tag == "Katalogkategorie":
                names[el.findtext("Id") or ""] = el.findtext("Name") or ""
                el.clear()
    return values, names


class Writers:
    """One deterministic gzip CSV per federal state, opened on first use."""

    def __init__(self, output: Path) -> None:
        self.output = output
        self.open: dict[str, tuple[object, gzip.GzipFile, io.TextIOWrapper, csv.writer]] = {}
        self.rows: Counter[str] = Counter()

    def write(self, land: str, row: list[str]) -> None:
        if land not in self.open:
            raw = (self.output / f"solar_units_land_{land}.csv.gz").open("wb")
            gz = gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9)
            text = io.TextIOWrapper(gz, encoding="utf-8", newline="")
            writer = csv.writer(text, lineterminator="\n")
            writer.writerow(COLUMNS)
            self.open[land] = (raw, gz, text, writer)
        self.open[land][3].writerow(row)
        self.rows[land] += 1

    def close(self) -> None:
        for raw, gz, text, _ in self.open.values():
            text.flush()
            text.detach()
            gz.close()
            raw.close()


def extract(zip_path: Path, output: Path, raw_out: Path | None = None, url: str | None = None,
            expect_sha256: str | None = None, hash_zip: bool = True) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    zip_sha = sha256_file(zip_path) if hash_zip else None
    if expect_sha256 and zip_sha != expect_sha256:
        raise SystemExit(f"{zip_path}: SHA-256 {zip_sha}, expected {expect_sha256}")
    z = zipfile.ZipFile(zip_path)
    values, names = catalogue(z)
    if raw_out is not None:
        raw_out.mkdir(parents=True, exist_ok=True)
        for member in CATALOGUE_MEMBERS:
            (raw_out / member).write_bytes(z.read(member))

    writers = Writers(output)
    members = solar_members(z)
    seen: Counter[str] = Counter()
    codes: dict[str, Counter[str]] = {c: Counter() for c in CODE_COLUMNS}
    for info in members:
        n = 0
        with z.open(info) as fh:
            for _, el in ET.iterparse(fh):
                if el.tag != "EinheitSolar":
                    continue
                rec = {child.tag: child.text for child in el}
                el.clear()
                row = [clean(rec.get(tag), kind) for tag, kind in FIELDS.values()]
                for column in CODE_COLUMNS:
                    codes[column][row[COLUMNS.index(column)]] += 1
                seen["energy_source_" + (rec.get("Energietraeger") or "")] += 1
                seen["system_status_" + (rec.get("EinheitSystemstatus") or "")] += 1
                writers.write(land_of(row[0]), row)
                n += 1
        seen["units"] += n
        print(f"{info.filename}: {n} units", flush=True)
    writers.close()

    files = []
    for land in sorted(writers.rows):
        path = output / f"solar_units_land_{land}.csv.gz"
        files.append({"file": path.name, "land": land, "rows": writers.rows[land],
                      "bytes": path.stat().st_size, "sha256": sha256_file(path)})

    def labels(column: str) -> dict[str, dict[str, object]]:
        return {code: {"label": values.get(code, ("", ""))[0],
                       "category": names.get(values.get(code, ("", ""))[1], ""), "units": count}
                for code, count in sorted(codes[column].items())}

    manifest = {
        "source": ATTRIBUTION,
        "source_page": SOURCE_PAGE,
        "licence": LICENCE,
        "raw_file": zip_path.name,
        "raw_url": url,
        "raw_bytes": zip_path.stat().st_size,
        "raw_sha256": zip_sha,
        "raw_members_read": [{"name": i.filename, "bytes": i.file_size, "compressed": i.compress_size,
                              "crc32": f"{i.CRC:08x}"} for i in members]
        + [{"name": i.filename, "bytes": i.file_size, "compressed": i.compress_size, "crc32": f"{i.CRC:08x}"}
           for i in z.infolist() if i.filename in CATALOGUE_MEMBERS],
        "columns": {column: {"xml": tag, "kind": kind} for column, (tag, kind) in FIELDS.items()},
        "codes": {column: labels(column) for column in CODE_COLUMNS},
        "checks": dict(sorted(seen.items())),
        "rows": sum(writers.rows.values()),
        "files": files,
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zip", type=Path, required=True, help="the Gesamtdatenexport zip")
    parser.add_argument("--output", type=Path, required=True, help="folder for the gzipped CSVs and manifest.json")
    parser.add_argument("--raw", type=Path, help="folder for byte copies of Katalogwerte.xml and Katalogkategorien.xml")
    parser.add_argument("--url", help="download URL of the zip, recorded in the manifest")
    parser.add_argument("--expect-sha256", help="stop unless the zip hashes to this value")
    args = parser.parse_args()
    manifest = extract(args.zip, args.output, args.raw, args.url, args.expect_sha256)
    print(json.dumps({"rows": manifest["rows"], "files": len(manifest["files"]), "checks": manifest["checks"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
