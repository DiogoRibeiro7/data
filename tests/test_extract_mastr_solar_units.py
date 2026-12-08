"""The MaStR solar extractor keeps the fields it promises, cuts dates to the month and drops identifiers."""

from __future__ import annotations

import csv
import gzip
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import extract_mastr_solar_units as ex  # noqa: E402


def utf16(xml: str) -> bytes:
    return ("﻿<?xml version='1.0' encoding='UTF-16'?>" + xml).encode("utf-16-le")


UNIT_A = (
    "<EinheitSolar><EinheitMastrNummer>SEE900000000001</EinheitMastrNummer><Gemeindeschluessel>05515000</Gemeindeschluessel>"
    "<Postleitzahl>48147</Postleitzahl><Ort>Münster</Ort><Strasse>Beispielweg</Strasse><Laengengrad>7.6</Laengengrad>"
    "<Inbetriebnahmedatum>2007-07-20</Inbetriebnahmedatum><Registrierungsdatum>2019-02-01</Registrierungsdatum>"
    "<EinheitBetriebsstatus>35</EinheitBetriebsstatus><ArtDerSolaranlage>853</ArtDerSolaranlage>"
    "<Nutzungsbereich>713</Nutzungsbereich><Einspeisungsart>689</Einspeisungsart><Nettonennleistung>3.960</Nettonennleistung>"
    "<Bruttoleistung>3.960</Bruttoleistung><ZugeordneteWirkleistungWechselrichter>4.000</ZugeordneteWirkleistungWechselrichter>"
    "<SpeicherAmGleichenOrt>1</SpeicherAmGleichenOrt><NichtVorhandenInMigriertenEinheiten>0</NichtVorhandenInMigriertenEinheiten>"
    "<Energietraeger>2495</Energietraeger><EinheitSystemstatus>472</EinheitSystemstatus></EinheitSolar>"
)
UNIT_B = (
    "<EinheitSolar><EinheitMastrNummer>SEE900000000002</EinheitMastrNummer><Gemeindeschluessel>09162000</Gemeindeschluessel>"
    "<GeplantesInbetriebnahmedatum>2027-03-01</GeplantesInbetriebnahmedatum><Registrierungsdatum>2026-09-30</Registrierungsdatum>"
    "<EinheitBetriebsstatus>31</EinheitBetriebsstatus><ArtDerSolaranlage>2961</ArtDerSolaranlage>"
    "<Nettonennleistung>0.800</Nettonennleistung><Bruttoleistung>0.880</Bruttoleistung>"
    "<NichtVorhandenInMigriertenEinheiten>1</NichtVorhandenInMigriertenEinheiten>"
    "<Energietraeger>2495</Energietraeger><EinheitSystemstatus>472</EinheitSystemstatus></EinheitSolar>"
)
UNIT_C = (
    "<EinheitSolar><EinheitMastrNummer>SEE900000000003</EinheitMastrNummer><Inbetriebnahmedatum>1900-01-01</Inbetriebnahmedatum>"
    "<DatumEndgueltigeStilllegung>2021-05-17</DatumEndgueltigeStilllegung><EinheitBetriebsstatus>38</EinheitBetriebsstatus>"
    "<Nettonennleistung>n/a</Nettonennleistung><Energietraeger>2495</Energietraeger><EinheitSystemstatus>472</EinheitSystemstatus></EinheitSolar>"
)
CATALOGUE = (
    "<Katalogwerte>"
    + "".join(f"<Katalogwert><Id>{i}</Id><Wert>{w}</Wert><KatalogKategorieId>{c}</KatalogKategorieId></Katalogwert>"
              for i, w, c in [("35", "In Betrieb", "4"), ("31", "In Planung", "4"), ("38", "Endgültig stillgelegt", "4"),
                              ("853", "Gebäudesolaranlage", "82"), ("2961", "Steckerfertige Solaranlage", "82"),
                              ("713", "Haushalt", "57"), ("689", "Teileinspeisung", "52")])
    + "</Katalogwerte>"
)
CATEGORIES = (
    "<Katalogkategorien>"
    + "".join(f"<Katalogkategorie><Id>{i}</Id><Name>{n}</Name></Katalogkategorie>"
              for i, n in [("4", "Betriebsstatus"), ("82", "Art der Solaranlage"), ("57", "SolarNutzungsbereich"),
                           ("52", "Einspeisungsart")])
    + "</Katalogkategorien>"
)


class Extract(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.zip = self.tmp / "Gesamtdatenexport_20261001_26.1.zip"
        with zipfile.ZipFile(self.zip, "w", zipfile.ZIP_DEFLATED) as z:
            # Member 10 must come after member 2: numeric, not alphabetical, order.
            z.writestr("EinheitenSolar_10.xml", utf16(f"<EinheitenSolar>{UNIT_C}</EinheitenSolar>"))
            z.writestr("EinheitenSolar_2.xml", utf16(f"<EinheitenSolar>{UNIT_A}{UNIT_B}</EinheitenSolar>"))
            z.writestr("AnlagenEegSolar_1.xml", utf16("<AnlagenEegSolar></AnlagenEegSolar>"))
            z.writestr("Katalogwerte.xml", utf16(CATALOGUE))
            z.writestr("Katalogkategorien.xml", utf16(CATEGORIES))
        self.manifest = ex.extract(self.zip, self.tmp / "derived", self.tmp / "raw", url="https://example.org/x.zip")

    def rows(self, land: str) -> tuple[list[dict[str, str]], str]:
        data = gzip.decompress((self.tmp / "derived" / f"solar_units_land_{land}.csv.gz").read_bytes()).decode("utf-8")
        return list(csv.DictReader(io.StringIO(data))), data

    def test_fields_months_and_partition(self) -> None:
        nrw, _ = self.rows("05")
        self.assertEqual(list(nrw[0]), ex.COLUMNS)
        self.assertEqual(nrw[0]["commissioned"], "2007-07")
        self.assertEqual(nrw[0]["registered"], "2019-02")
        self.assertEqual((nrw[0]["status"], nrw[0]["kind"], nrw[0]["use"], nrw[0]["feed_in"]), ("35", "853", "713", "689"))
        self.assertEqual((nrw[0]["kw_net"], nrw[0]["kw_gross"], nrw[0]["kw_inverter"]), ("3.960", "3.960", "4.000"))
        self.assertEqual((nrw[0]["storage_on_site"], nrw[0]["not_migrated"]), ("1", "0"))
        bavaria, _ = self.rows("09")
        self.assertEqual((bavaria[0]["planned"], bavaria[0]["commissioned"], bavaria[0]["kind"]), ("2027-03", "", "2961"))
        unknown, _ = self.rows("xx")
        self.assertEqual((unknown[0]["ags"], unknown[0]["commissioned"], unknown[0]["closed"], unknown[0]["kw_net"]),
                         ("", "1900-01", "2021-05", ""))

    def test_no_identifiers_or_addresses(self) -> None:
        text = "".join(self.rows(land)[1] for land in ("05", "09", "xx"))
        for secret in ("SEE9000", "48147", "Münster", "Beispielweg", "7.6", "2007-07-20"):
            self.assertNotIn(secret, text)

    def test_manifest_counts_codes_and_hashes(self) -> None:
        m = self.manifest
        self.assertEqual(m["rows"], 3)
        self.assertEqual([f["land"] for f in m["files"]], ["05", "09", "xx"])
        self.assertEqual(m["checks"]["units"], 3)
        self.assertEqual(m["checks"]["energy_source_2495"], 3)
        self.assertEqual([r["name"] for r in m["raw_members_read"]][:2], ["EinheitenSolar_2.xml", "EinheitenSolar_10.xml"])
        self.assertEqual(m["codes"]["kind"]["2961"], {"label": "Steckerfertige Solaranlage", "category": "Art der Solaranlage", "units": 1})
        self.assertEqual(m["codes"]["use"][""]["units"], 2)
        self.assertEqual(len(m["raw_sha256"]), 64)
        self.assertEqual((self.tmp / "raw" / "Katalogwerte.xml").read_bytes()[:2], b"\xff\xfe")
        json.dumps(m)

    def test_same_zip_same_bytes(self) -> None:
        again = ex.extract(self.zip, self.tmp / "again", None)
        self.assertEqual([f["sha256"] for f in again["files"]], [f["sha256"] for f in self.manifest["files"]])

    def test_wrong_hash_stops(self) -> None:
        with self.assertRaises(SystemExit):
            ex.extract(self.zip, self.tmp / "bad", None, expect_sha256="0" * 64)


if __name__ == "__main__":
    unittest.main()
