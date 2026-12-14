"""Offline checks for the US wealth workbook identity capture."""

from __future__ import annotations

import io
import unittest
from zipfile import ZipFile

from scripts.capture_us_wealth_sources import validate_url, workbook_sheets


def synthetic_workbook(xml: str) -> bytes:
    """Build a minimal in-memory ZIP for worksheet inventory tests."""
    stream = io.BytesIO()
    with ZipFile(stream, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("xl/workbook.xml", xml)
    return stream.getvalue()


class WealthCaptureTests(unittest.TestCase):
    def test_inventory(self) -> None:
        data = synthetic_workbook(
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<sheets><sheet name="Table B1"/><sheet name="Figure 1"/></sheets>'
            '</workbook>'
        )
        self.assertEqual(workbook_sheets(data), ["Table B1", "Figure 1"])

    def test_invalid_archive(self) -> None:
        with self.assertRaises(ValueError):
            workbook_sheets(b"<html>Error</html>")

    def test_empty_workbook(self) -> None:
        with self.assertRaises(ValueError):
            workbook_sheets(synthetic_workbook("<workbook/>"))

    def test_url_policy(self) -> None:
        validate_url("https://gabriel-zucman.eu/files/test.xlsx")
        for url in (
            "http://gabriel-zucman.eu/files/test.xlsx",
            "https://gabriel-zucman.eu.example.com/test.xlsx",
            "https://other.example/test.xlsx",
            "https://name@gabriel-zucman.eu/test.xlsx",
        ):
            with self.subTest(url=url), self.assertRaises(ValueError):
                validate_url(url)


if __name__ == "__main__":
    unittest.main()
