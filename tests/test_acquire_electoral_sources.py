"""Offline fixtures for the electoral-source acquisition contract."""
from __future__ import annotations

import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import acquire_electoral_sources as acq

SQLITE = b"SQLite format 3\x00" + b"fixture only"
PDF = b"%PDF-1.7\nfixture only\n"


def metadata() -> dict:
    """Synthetic Dataverse envelope with actual fixture checksums."""
    files = []
    for index, (name, data) in enumerate(
        (("parlgov-experimental.db", SQLITE), ("codebook.pdf", PDF)), start=10
    ):
        files.append({
            "restricted": False,
            "dataFile": {
                "id": index, "filename": name, "filesize": len(data),
                "checksum": {"type": "MD5", "value": hashlib.md5(
                    data, usedforsecurity=False).hexdigest()},
            },
        })
    return {"status": "OK", "data": {
        "versionNumber": 1, "versionMinorNumber": 0, "versionState": "RELEASED",
        "datasetPersistentId": acq.DOI,
        "license": {"uri": "https://creativecommons.org/publicdomain/zero/1.0/"},
        "files": files,
    }}


class ElectoralAcquisitionTests(unittest.TestCase):
    def plan(self) -> dict:
        return acq.parlgov_plan(metadata(), "Synthetic release fixture")

    def test_exact_release_and_original_download(self) -> None:
        plan = self.plan()
        self.assertEqual(acq.validate_plan(plan).profile, "parlgov-2024-v1")
        self.assertTrue(all(f["url"].endswith("?format=original") for f in plan["files"]))

    def test_select_full_database_from_multi_file_release(self) -> None:
        payload = metadata()
        files = payload["data"]["files"]
        stable = copy.deepcopy(files[0])
        stable["dataFile"].update(id=20, filename="parlgov-stable.db")
        # An alternative representation is not the selected database and
        # must not trigger the selected-file access checks.
        stable["restricted"] = True
        files.insert(0, stable)
        alternate = copy.deepcopy(files[-1])
        alternate["dataFile"].update(id=21, filename="parlgov-codebook.pdf")
        files.append(alternate)
        plan = acq.parlgov_plan(payload, "Multiple publisher representations")
        selected = {f["role"]: f for f in plan["files"]}
        self.assertEqual(selected["database"]["filename"], "parlgov-experimental.db")
        self.assertEqual(selected["database"]["url"],
                         f"{acq.DATAVERSE}/api/access/datafile/10?format=original")
        self.assertEqual(selected["codebook"]["filename"], "codebook.pdf")

    def test_reject_missing_or_duplicate_full_database(self) -> None:
        payload = metadata()
        payload["data"]["files"][0]["dataFile"]["filename"] = "parlgov-stable.db"
        with self.assertRaisesRegex(ValueError, "exactly one parlgov-experimental"):
            acq.parlgov_plan(payload, "Missing full database")
        payload = metadata()
        payload["data"]["files"].append(copy.deepcopy(payload["data"]["files"][0]))
        with self.assertRaisesRegex(ValueError, "exactly one parlgov-experimental"):
            acq.parlgov_plan(payload, "Duplicate full database")

    def test_codebook_selection_and_ambiguity(self) -> None:
        payload = metadata()
        payload["data"]["files"][1]["dataFile"]["filename"] = "parlgov-codebook.pdf"
        selected = acq.parlgov_plan(payload, "Single alternate codebook")
        self.assertEqual(selected["files"][0]["filename"], "parlgov-codebook.pdf")
        alternate = copy.deepcopy(payload["data"]["files"][1])
        alternate["dataFile"].update(id=22, filename="second-codebook.pdf")
        payload["data"]["files"].append(alternate)
        with self.assertRaisesRegex(ValueError, "one identifiable release codebook"):
            acq.parlgov_plan(payload, "Ambiguous codebooks")

    def test_reject_wrong_version_license_and_restriction(self) -> None:
        for field, value in (("versionMinorNumber", 1),
                             ("datasetPersistentId", "doi:wrong"),
                             ("versionState", "DRAFT"),
                             ("license", {"uri": "https://example.org/terms"})):
            with self.subTest(field=field):
                payload = metadata()
                payload["data"][field] = value
                with self.assertRaises(ValueError):
                    acq.parlgov_plan(payload, "fixture")
        payload = metadata()
        payload["data"]["files"][0]["restricted"] = True
        with self.assertRaises(ValueError):
            acq.parlgov_plan(payload, "fixture")

    def test_reject_unsafe_and_incomplete_plan(self) -> None:
        for key, value in (("filename", "../escape.pdf"),
                           ("url", "http://dataverse.harvard.edu/api/access/datafile/10"),
                           ("publisher_checksum", "bad")):
            with self.subTest(key=key):
                plan = self.plan()
                plan["files"][0][key] = value
                with self.assertRaises(ValueError):
                    acq.validate_plan(plan)
        plan = self.plan()
        plan["files"].pop()
        with self.assertRaises(ValueError):
            acq.validate_plan(plan)
        plan = self.plan()
        plan["local_research_access_reviewed"] = False
        with self.assertRaises(ValueError):
            acq.validate_plan(plan)

    def test_stage_and_verify_then_reject_changed_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            source = root / "inputs"
            source.mkdir()
            (source / "parlgov-experimental.db").write_bytes(SQLITE)
            (source / "codebook.pdf").write_bytes(PDF)
            output = root / "captured"
            with patch.object(acq, "open_public", side_effect=AssertionError("network used")):
                receipt = acq.stage(self.plan(), output, source)
            digest = hashlib.sha256(receipt.read_bytes()).hexdigest()
            result = json.loads(receipt.read_bytes())
            self.assertTrue(all(f["publisher_checksum_verified"] for f in result["files"]))
            self.assertFalse(result["analytical_schema_verified"])
            acq.verify(output, digest)
            (output / "raw" / "codebook.pdf").write_bytes(PDF + b"changed")
            with self.assertRaisesRegex(ValueError, "changed"):
                acq.verify(output, digest)
            with self.assertRaises(FileExistsError):
                acq.stage(self.plan(), output, source)

    def test_checksum_failure_never_promotes_partial_directory(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root / "parlgov-experimental.db").write_bytes(SQLITE)
            (root / "codebook.pdf").write_bytes(PDF[:-1] + b"!")
            output = root / "captured"
            with self.assertRaisesRegex(ValueError, "checksum"):
                acq.stage(self.plan(), output, root)
            self.assertFalse(output.exists())
            self.assertEqual(list(root.glob(".electoral-*")), [])

    def test_repdem_partial_profile_cannot_claim_full_capture(self) -> None:
        files = []
        for role, name, kind in (
            ("elections", "elections.csv", "csv"),
            ("alliances", "alliances.csv", "csv"),
            ("election_codebook", "election.pdf", "pdf"),
            ("party_codebook", "party.pdf", "pdf"),
        ):
            files.append({"role": role, "filename": name, "format": kind,
                          "url": f"https://repdem.org/index.php/download/128/example/{name}"})
        payload = {
            "schema_version": 1, "profile": "repdem-election-2026-10",
            "release": "2026.10", "registry_commit": acq.REGISTRY_COMMIT,
            "storage": "local-only", "review_note": "Fixture, not live permissions",
            "local_research_access_reviewed": True, "files": files,
        }
        acq.validate_plan(payload)
        full = copy.deepcopy(payload)
        full["profile"] = "repdem-full-2026-10"
        with self.assertRaises(ValueError):
            acq.validate_plan(full)
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root / "elections.csv").write_text("wrong,columns\n1,2\n")
            (root / "alliances.csv").write_text(
                "country_id,country_elec_id,elecdate,alliance_id,alliance_vote_share,alliance_seats\n"
                "1,101,2000-01-01,10101,20,10\n"
            )
            for name in ("election.pdf", "party.pdf"):
                (root / name).write_bytes(PDF)
            with self.assertRaisesRegex(ValueError, "Missing required elections columns"):
                acq.stage(payload, root / "result", root)
            self.assertFalse((root / "result").exists())


if __name__ == "__main__":
    unittest.main()
