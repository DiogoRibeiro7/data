#!/usr/bin/env python3
"""Regenerate every derived catalogue and report in the order they depend on each other.

The generators read each other's outputs, so the sequence runs twice before a final
validation. Workflows call this one script instead of repeating the list, and pull requests
no longer need to carry regenerated files: the "Regenerate registry artifacts" workflow
commits them on main.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

GENERATORS = (
    "generate_external_catalog",
    "generate_consumer_catalog",
    "generate_provenance_debt",
    "generate_preservation_eligibility",
    "registry_quality",
    "generate_lifecycle_report",
    "generate_registry_changelog",
    "generate_static_distribution",
)


def run(root: Path, passes: int = 2) -> None:
    """Write the dataset catalogue and every generated report, then validate the result."""

    scripts = root / "scripts"
    for _ in range(passes):
        subprocess.run([sys.executable, str(scripts / "validate_repository.py"), "--write-catalog"], check=True, cwd=root)
        for name in GENERATORS:
            subprocess.run([sys.executable, str(scripts / f"{name}.py"), "--write"], check=True, cwd=root)
    subprocess.run([sys.executable, str(scripts / "validate_repository.py")], check=True, cwd=root)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    try:
        run(args.root.resolve())
    except subprocess.CalledProcessError as exc:
        print(f"Generation failed in {Path(str(exc.cmd[1])).name}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
