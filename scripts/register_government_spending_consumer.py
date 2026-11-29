"""Register verified downstream use of the immutable fiscal-accounting source."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from urllib.request import urlopen

import yaml

SLUG = "eurostat-government-spending-gdp-2026-11-28"
REGISTRY = "09351da319637ac0c5dc40793d707919949fbaf7"
CONSUMER = "e699c5341bc31eb6764057e800a851bcf5ed7fb0"
RECORD = f"datasets/{SLUG}/metadata.yaml"
CONTRACT_URL = (
    "https://raw.githubusercontent.com/DiogoRibeiro7/Medium-Blog/"
    f"{CONSUMER}/data_sources/{SLUG}.json"
)
EXPECTED = {
    "raw/fiscal.json": (110701, "79b09a14b89cf193b4d228e7d598a81389e041e3f8b3ff85a3efe56e3e16addb"),
    "raw/growth.json": (12642, "86872573b552ba3cdb4ea4b61b3032fdd31bc3ac78a7b6ded8edbeccb8b3c463"),
    "raw/nominal_gdp.json": (16643, "2b6fe8c0aa069974f13cf582c34755d4227397638123b4cc7fe8d597b3be9a16"),
    "raw/manifest.json": (2497, "464eabbea0850dfa7d0114901286181fb64f94631cc6bb526b74725915979842"),
}


def pinned_bytes(path: str) -> bytes:
    """Read bytes directly from the immutable registry Git revision."""
    return subprocess.check_output(["git", "show", f"{REGISTRY}:{path}"])


def main() -> None:
    """Verify every file, then stage the consumer and remove its exemption."""
    with urlopen(CONTRACT_URL, timeout=60) as response:
        contract = json.load(response)
    if (contract["repository"], contract["commit"], contract["dataset"],
        contract["layer"], contract["record"]) != (
        "DiogoRibeiro7/data", REGISTRY, SLUG, "canonical", RECORD
    ):
        raise ValueError("Unexpected consumer contract identity")
    files = contract["files"]
    if len(files) != len(EXPECTED) or {e["path"] for e in files} != set(EXPECTED):
        raise ValueError("Unexpected contract file list")
    metadata_bytes = pinned_bytes(RECORD)
    if Path(RECORD).read_bytes() != metadata_bytes:
        raise ValueError("Current metadata differs from pinned registry")
    metadata = yaml.safe_load(metadata_bytes)
    registered = {entry["path"]: entry["sha256"] for entry in metadata["files"]}
    for entry in files:
        relative = entry["path"]
        size, digest = EXPECTED[relative]
        path = f"datasets/{SLUG}/{relative}"
        url = f"https://raw.githubusercontent.com/DiogoRibeiro7/data/{REGISTRY}/{path}"
        if (entry["bytes"], entry["sha256"], entry["url"]) != (size, digest, url):
            raise ValueError(f"Consumer contract differs: {relative}")
        raw = pinned_bytes(path)
        if (len(raw), hashlib.sha256(raw).hexdigest()) != (size, digest):
            raise ValueError(f"Registry bytes differ: {relative}")
        if registered.get(relative) != digest or Path(path).read_bytes() != raw:
            raise ValueError(f"Current registry differs: {relative}")

    target = Path("consumers/medium-blog") / f"{SLUG}.yaml"
    if target.exists():
        raise FileExistsError(target)
    policy_path = Path("reports/canonical-adoption-policy.json")
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    old = policy["exemptions"]
    new = [record for record in old if record["dataset_id"] != SLUG]
    if len(old) - len(new) != 1:
        raise ValueError("Expected exactly one temporary dataset exemption")
    target.write_text(
        yaml.safe_dump({
            "schema_version": 1,
            "status": "active",
            "consumer_id": "medium-blog",
            "consumer_repository": "DiogoRibeiro7/Medium-Blog",
            "dataset_id": SLUG,
            "registry_layer": "canonical",
            "registry_repository": "DiogoRibeiro7/data",
            "registry_commit": REGISTRY,
            "path": f"datasets/{SLUG}/raw/fiscal.json",
            "sha256": EXPECTED["raw/fiscal.json"][1],
            "consumer_commit": CONSUMER,
            "evidence_url": (
                f"https://github.com/DiogoRibeiro7/Medium-Blog/blob/"
                f"{CONSUMER}/data_sources/{SLUG}.json"
            ),
            "notes": (
                "The implemented consumer verifies all four exact-byte canonical files "
                "(paths, sizes and SHA-256), including the acquisition manifest. "
                "Full-data reproducibility workflow 46203609239 passed, producing 837 "
                "country-years, seven numerical/metadata output files and four PNG figures."
            ),
        }, sort_keys=False), encoding="utf-8"
    )
    policy["exemptions"] = new
    policy_path.write_text(json.dumps(policy, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
