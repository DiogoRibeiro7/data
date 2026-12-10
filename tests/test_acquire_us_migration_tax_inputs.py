"""Offline contracts for tax-source acquisition and restricted-data handling."""
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from acquire_us_migration_tax_inputs import (
    CENSUS_URL, ITEP_URL, TAXMATH_BASE, TAXMATH_FILES,
    acquire, digest, inspect_itep, validate_census,
    validate_release_manifest, validate_taxmath, workbook_inventory,
)


def workbook(name: str) -> bytes:
    """Construct a synthetic workbook inventory, not empirical data."""
    xml = (
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheets><sheet name="{name}" sheetId="1"/></sheets></workbook>'
    )
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("xl/workbook.xml", xml)
        archive.writestr("xl/worksheets/sheet1.xml", "<worksheet/>")
    return buffer.getvalue()


def release_manifest(files: dict[str, tuple[int, int, str]]) -> bytes:
    """Create a release manifest for deterministic tests."""
    return json.dumps({
        "version": 9, "released": "2026-11-26",
        "license": {"id": "CC-BY-4.0"},
        "files": [{"name": name, "bytes": size, "rows": count, "sha256": sha}
                  for name, (size, count, sha) in files.items()],
    }).encode()


class TaxAcquisitionTests(unittest.TestCase):
    def test_workbook_contract(self) -> None:
        raw = workbook("STC_Historical_DB (2025)")
        self.assertEqual(validate_census(raw)["sheets"], ["STC_Historical_DB (2025)"])
        with self.assertRaisesRegex(ValueError, "Unexpected historical"):
            validate_census(workbook("Unrelated"))
        with self.assertRaises(zipfile.BadZipFile):
            workbook_inventory(b"<html>not an XLSX</html>")

    def test_release_identity_and_licence(self) -> None:
        raw = release_manifest(TAXMATH_FILES)
        validate_release_manifest(raw)
        with self.assertRaisesRegex(ValueError, "Unexpected TaxMath licence"):
            validate_release_manifest(raw.replace(b"CC-BY-4.0", b"CC-BY-NC-4.0"))
        with self.assertRaisesRegex(ValueError, "Release identity mismatch"):
            validate_release_manifest(raw.replace(
                next(iter(TAXMATH_FILES.values()))[2].encode(), b"0" * 64
            ))

    def test_exact_csv_bytes_and_row_count(self) -> None:
        raw = b"state,year\nAL,2025\n"
        files = {"fixture.csv": (len(raw), 1, digest(raw))}
        with patch("acquire_us_migration_tax_inputs.TAXMATH_FILES", files):
            self.assertEqual(validate_taxmath("fixture.csv", raw)["rows"], 1)
            with self.assertRaisesRegex(ValueError, "byte identity"):
                validate_taxmath("fixture.csv", raw + b"\n")

    def test_itep_unavailable_is_explicit(self) -> None:
        with patch("acquire_us_migration_tax_inputs.download",
                   side_effect=OSError("blocked")):
            receipt = inspect_itep()
        self.assertEqual(receipt["status"], "unavailable")
        self.assertFalse(receipt["raw_retained"])

    def test_public_artifact_never_retains_itep_bytes(self) -> None:
        raw = b"state,year\nAL,2025\n"
        files = {"fixture.csv": (len(raw), 1, digest(raw))}
        itep_bytes = workbook("Statutory rates")
        responses = {
            CENSUS_URL: workbook("STC_Historical_DB (2025)"),
            TAXMATH_BASE + "manifest.json": release_manifest(files),
            TAXMATH_BASE + "fixture.csv": raw,
            ITEP_URL: itep_bytes,
        }
        with TemporaryDirectory() as directory:
            output = Path(directory) / "candidate"
            with patch("acquire_us_migration_tax_inputs.TAXMATH_FILES", files), \
                 patch("acquire_us_migration_tax_inputs.download",
                       side_effect=responses.__getitem__):
                acquire(output, inspect_historical_rates=True)
            manifest = json.loads((output / "manifest.json").read_text())
            receipt = manifest["itep_historical_rates"]
            self.assertEqual(receipt["sha256"], digest(itep_bytes))
            self.assertFalse(receipt["raw_retained"])
            self.assertEqual(receipt["status"], "identity-reviewed")
            self.assertEqual(len(manifest["files"]), 3)
            self.assertFalse(any(path.read_bytes() == itep_bytes for path in output.iterdir()))


if __name__ == "__main__":
    unittest.main()
