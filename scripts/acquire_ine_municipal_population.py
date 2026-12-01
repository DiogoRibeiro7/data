"""Download INE resident population estimates by municipality (indicator 0008273, both sexes, all ages) for
one reference year, as an auditable candidate; never promote it automatically."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://www.ine.pt/ine/json_indicador/pindica.jsp"
INDICATOR = "0008273"


def request_url(year: int) -> str:
    return BASE + "?" + urlencode({"op": "2", "varcd": INDICATOR, "Dim1": f"S7A{year}", "Dim3": "T", "Dim4": "T", "lang": "PT"})


def acquire(output: Path, year: int) -> None:
    output.mkdir(parents=True, exist_ok=False)
    url = request_url(year)
    with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=180) as r:
        raw = r.read()
    payload = json.loads(raw)
    rows = payload[0]["Dados"][str(year)]
    municipalities = [x for x in rows if len(x["geocod"]) == 7]
    if len(municipalities) != 308:
        raise ValueError(f"expected 308 municipalities, received {len(municipalities)}")
    name = f"population_{year}.json"
    (output / name).write_bytes(raw)
    manifest = {"status": "candidate-not-canonical", "source": "INE, Statistics Portugal",
                "files": [{"path": name, "indicator": INDICATOR, "url": url, "bytes": len(raw),
                           "sha256": hashlib.sha256(raw).hexdigest(), "rows": len(rows),
                           "municipalities": len(municipalities),
                           "source_updated": payload[0].get("DataUltimoAtualizacao"),
                           "retrieved_utc": datetime.now(timezone.utc).isoformat()}]}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--year", type=int, default=2023)
    a = p.parse_args()
    acquire(a.output, a.year)


if __name__ == "__main__":
    main()
