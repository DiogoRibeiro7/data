"""Download the European Commission's cohesion open data on how fast EU funds were paid out and spent, for the
2007-2013, 2014-2020 and 2021-2027 programme periods, as an auditable candidate. Never promote it automatically.

Six Socrata responses from cohesiondata.ec.europa.eu, each ordered so that a repeated download is comparable:
annual payments by country (2007-2013), programme allocations and closure payments (2007-2013), programme payments by
year (2014-2020 and 2021-2027), and two grouped queries of planned, selected and spent amounts by country, fund and
year (2014-2020) or reporting cycle (2021-2027). The manifest records each source view's name, last update and column
definitions. The view metadata itself is not stored, because it names the staff who maintain the views.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HOST = "https://cohesiondata.ec.europa.eu"
LICENSE_URL = "https://commission.europa.eu/legal-notice_en"
LIMIT = 500000
# file name -> (view id, SoQL parameters, columns that must be present)
QUERIES: dict[str, tuple[str, list[tuple[str, str]], set[str]]] = {
    "kk86-ceun_payments_2007_2013.csv": ("kk86-ceun", [("$order", "country,fund,year")], {"country", "year", "fund", "total_paid", "advance", "interim", "final"}),
    "aqhg-azqx_programmes_2007_2013.csv": ("aqhg-azqx", [("$order", "ms,cci,fund")], {"ms", "cci", "fund", "objective", "initially_planned_eu_amount", "total_net_payments"}),
    "gayr-92qh_payments_2014_2020.csv": ("gayr-92qh", [("$order", "ms,cci,fund,category_of_region,year")],
                                         {"ms", "cci", "fund", "year", "net_planned_eu_amount", "net_interim_payments", "total_net_payments"}),
    "pbbz-hmfu_payments_2021_2027.csv": ("pbbz-hmfu", [("$order", "ms,cci,fund,category_of_region,year")],
                                         {"ms", "cci", "fund", "year", "actual_plan_eu_amt_latest_adop", "net_interim_payments", "total_net_payments"}),
    "99js-gm52_planned_selected_spent_2014_2020.csv": ("99js-gm52", [
        ("$select", "ms,fund,year,sum(eu_amount) as eu_planned,sum(total_amount) as total_planned,"
                    "sum(total_eligible_cost) as total_selected,sum(total_eligible_expenditure) as total_spent"),
        ("$group", "ms,fund,year"), ("$order", "ms,fund,year")], {"ms", "fund", "year", "eu_planned", "total_planned", "total_selected", "total_spent"}),
    "3git-md5z_planned_selected_spent_2021_2027.csv": ("3git-md5z", [
        ("$select", "ms,fund,tod_cycle,tod_year,sum(eu_amount) as eu_planned,sum(total_amount) as total_planned,"
                    "sum(total_eligiblecost_of_selectedoperations) as total_selected,sum(totalspendeligibleexpenditure_declared) as total_spent"),
        ("$where", "dimension_type='Intervention Field'"), ("$group", "ms,fund,tod_cycle,tod_year"), ("$order", "ms,fund,tod_cycle,tod_year")],
        {"ms", "fund", "tod_cycle", "tod_year", "eu_planned", "total_planned", "total_selected", "total_spent"}),
}  # fmt: skip
# Greece is GR in the older views and EL in the 2021-2027 ones; the 2007-2013 annual table uses country names.
REQUIRED = {"PT", "IT", "ES", "HR"}


def data_url(view: str, params: list[tuple[str, str]]) -> str:
    return f"{HOST}/resource/{view}.csv?" + urlencode([*params, ("$limit", str(LIMIT))])


def metadata_url(view: str) -> str:
    return f"{HOST}/api/views/{view}.json"


def validate_csv(raw: bytes, columns: set[str]) -> int:
    """Reject error pages, missing columns, truncated responses and responses without the southern countries."""
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    if not rows:
        raise ValueError("empty response")
    missing = columns - set(rows[0])
    if missing:
        raise ValueError(f"columns missing: {sorted(missing)}")
    if len(rows) >= LIMIT:
        raise ValueError("response reached the row limit and may be truncated")
    key = "ms" if "ms" in rows[0] else "country"
    present = {r[key] for r in rows}
    if key == "ms" and not REQUIRED <= present:
        raise ValueError(f"countries missing: {sorted(REQUIRED - present)}")
    if key == "country" and not {"Portugal", "Italy", "Spain", "Greece"} <= present:
        raise ValueError("countries missing")
    return len(rows)


def fetch(url: str) -> bytes:
    with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=600) as response:
        return response.read()


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for filename, (view, params, columns) in QUERIES.items():
        url = data_url(view, params)
        raw = fetch(url)
        n = validate_csv(raw, columns)
        (output / filename).write_bytes(raw)
        meta = json.loads(fetch(metadata_url(view)))
        columns_doc = {c["fieldName"]: c.get("description", "") for c in meta.get("columns", [])}
        files.append({"path": filename, "view": view, "view_name": meta.get("name"), "url": url, "metadata_url": metadata_url(view),
                      "bytes": len(raw), "rows": n, "sha256": hashlib.sha256(raw).hexdigest(), "rows_updated_at": meta.get("rowsUpdatedAt"),
                      "retrieved_utc": datetime.now(timezone.utc).isoformat(), "column_definitions": columns_doc})  # fmt: skip
    manifest = {"status": "candidate-not-canonical", "source": "European Commission, Cohesion Open Data Platform", "reuse_policy": LICENSE_URL,
                "files": files}  # fmt: skip
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    acquire(p.parse_args().output)


if __name__ == "__main__":
    main()
