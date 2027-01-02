"""Offline inspection tests: all Stata, DOCX and CSV contents are synthetic."""
from __future__ import annotations

import hashlib
import io
import importlib.util
import unittest
import zipfile
from unittest.mock import patch

from scripts import inspect_lottery_inputs as audit


def make_zip(files: dict[str, bytes]) -> bytes:
    result = io.BytesIO()
    with zipfile.ZipFile(result, "w") as archive:
        for path, data in files.items():
            archive.writestr(path, data)
    return result.getvalue()


def pin(body: bytes) -> dict[str, object]:
    return {"source": "fixture", "archive": {
        "url": "https://example.test/fixture.zip", "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
    }}


class AuditTests(unittest.TestCase):
    def test_pinned_bytes_reject_revision(self) -> None:
        body = b"abc"
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            audit.verified_bytes(pin(body), lambda url, limit: b"xyz")

    def test_word_excerpt_redacts_email(self) -> None:
        xml = b'''<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
        <w:body><w:p><w:r><w:t>Restricted survey fixture: test@example.com</w:t></w:r></w:p>
        <w:p><w:r><w:t>Irrelevant text</w:t></w:r></w:p></w:body></w:document>'''
        excerpts = audit.readme_excerpts(make_zip({"word/document.xml": xml}))
        self.assertEqual(excerpts, ["Restricted survey fixture: [email redacted]"])

    @unittest.skipUnless(importlib.util.find_spec("pandas"), "Requires pinned metadata reader; run in lottery inspection CI")
    def test_stata_schema_reads_no_observations(self) -> None:
        import pandas as pd

        buffer = io.BytesIO()
        frame = pd.DataFrame({"income": [1, 2], "lottery_spending": [0.0, 7.5]})
        frame.to_stata(buffer, write_index=False,
                       variable_labels={"income": "Household income", "lottery_spending": "Monthly lottery spending"},
                       value_labels={"income": {1: "Low", 2: "High"}})
        with patch("pandas.io.stata.StataReader.read", side_effect=AssertionError("Must not read observations")):
            schema = audit.stata_schema(buffer.getvalue())
        self.assertEqual(schema["header_observation_count"], 2)
        self.assertEqual(schema["records_read"], 0)
        self.assertEqual(schema["columns"][0]["codebook_values"], {"1": "Low", "2": "High"})
        self.assertNotIn("7.5", str(schema))

    @unittest.skipUnless(importlib.util.find_spec("openpyxl"), "Requires pinned workbook reader; run in lottery inspection CI")
    def test_codebook_inventory_only(self) -> None:
        import openpyxl

        buffer = io.BytesIO()
        workbook = openpyxl.Workbook()
        workbook.active.title = "Definitions"
        workbook.active.append(["variable", "description"])
        workbook.active.append(["x", "fixture only"])
        workbook.save(buffer)
        result = audit.codebook_schema(buffer.getvalue())
        self.assertEqual(result["sheets"], [{"name": "Definitions", "rows": 2, "columns": 2}])
        self.assertNotIn("fixture only", str(result))

    def test_census_archive_metadata(self) -> None:
        body = make_zip({"table.csv": b"year,amount\n2024,100\n2023,90\n", "readme.txt": b"Nominal USD"})
        result = audit.inspect_census(pin(body), lambda url, limit: body)
        table = next(member for member in result["members"] if member["path"] == "table.csv")
        self.assertEqual(table["csv"]["header"], ["year", "amount"])
        self.assertEqual(table["csv"]["rows_after_header"], 2)
        self.assertEqual(table["csv"]["row_widths"], {2: 2})

    def test_csv_nonconstant_width_is_visible(self) -> None:
        result = audit.inspect_csv(b"a,b\n1,2\n3\n")
        self.assertEqual(result["row_widths"], {2: 1, 1: 1})


if __name__ == "__main__":
    unittest.main()
