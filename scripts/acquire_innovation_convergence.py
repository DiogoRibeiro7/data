"""Acquire review-only innovation indicators for comparative economic research.

The original convergence scope remains available by explicit request. The
European Paradox scope requests only missing geographies. Neither scope
promotes canonical snapshots or writes to cloud storage. Provider manifests
retain exact source bytes, observation coverage and release evidence.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import time
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

COUNTRIES = ("CZE", "DEU", "ESP", "JPN", "POL", "PRT", "USA")
EU27 = (
    "AUT", "BEL", "BGR", "HRV", "CYP", "CZE", "DNK", "EST", "FIN",
    "FRA", "DEU", "GRC", "HUN", "IRL", "ITA", "LVA", "LTU", "LUX",
    "MLT", "NLD", "POL", "PRT", "ROU", "SVK", "SVN", "ESP", "SWE",
)
# These are complements of the original seven-country snapshots. OECD
# MSTI does not expose separate Cyprus and Malta series in this selection;
# the provider's fixed-membership EU27_2020 aggregate is retained separately.
WDI_SUPPLEMENT = tuple(sorted((set(EU27) | {"CHN", "GBR", "EUU"}) - set(COUNTRIES)))
OECD_SUPPLEMENT = tuple(sorted(
    (set(EU27) | {"CHN", "GBR", "EU27_2020"}) - set(COUNTRIES) - {"CYP", "MLT"}
))
LEGACY_REQUIRED = ("PRT", "POL")
SCOPES = (
    "convergence", "european-paradox", "european-paradox-output",
    "european-paradox-market",
)
WDI_OUTPUT_COUNTRIES = tuple(sorted(set(COUNTRIES) | set(WDI_SUPPLEMENT)))
OECD_OUTPUT_COUNTRIES = tuple(sorted(set(COUNTRIES) | set(OECD_SUPPLEMENT)))
WDI_PUBLICATIONS = {"IP.JRN.ARTC.SC": "Scientific and technical journal articles"}
# These are new indicators, not re-downloads of the existing R&D, patent,
# publication, GDP, population or manufacturing-share snapshots.
WDI_MARKET_COUNTRIES = tuple(sorted(set(WDI_OUTPUT_COUNTRIES) | {"WLD"}))
WDI_MARKET = {
    "NV.IND.MANF.KD": "Manufacturing value added (constant 2015 US dollars)",
    "NV.IND.MANF.CD": "Manufacturing value added (current US dollars)",
    "BX.GSR.ROYL.CD": "Charges for the use of intellectual property, receipts (BoP, current US dollars)",
    "BM.GSR.ROYL.CD": "Charges for the use of intellectual property, payments (BoP, current US dollars)",
    "TX.VAL.TECH.MF.ZS": "High-technology exports (% of manufactured exports)",
}
# Preserve signed balance-of-payments corrections rather than clipping
# or taking absolute values. Other selected measures are nonnegative.
WDI_SIGNED = frozenset({"BX.GSR.ROYL.CD", "BM.GSR.ROYL.CD"})
TRIADIC_MEASURE = "P_TRIAD"
PREVIOUS_WDI_RELEASE = "2026-11-11"
START, END = 1995, 2024
YEARS = tuple(range(START, END + 1))
WDI = {
    "GB.XPD.RSDV.GD.ZS": "GERD (% of GDP)",
    "SP.POP.SCIE.RD.P6": "Researchers (FTE per million people)",
    "IP.PAT.RESD": "Resident patent applications",
    "IP.PAT.NRES": "Nonresident patent applications",
}
WB_BASE = "https://api.worldbank.org/v2"
WB_TERMS = "https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets"
OECD_BASE = "https://sdmx.oecd.org/public/rest"
OECD_FLOW = "OECD.STI.STP,DSD_MSTI@DF_MSTI,1.3"
OECD_TERMS = "https://www.oecd.org/en/about/terms-conditions.html"
OECD_MEASURES = {"B": "BERD", "G": "GERD"}
MAX_BYTES = 16 * 1024 * 1024
AGENT = "research-data-registry/1.0"


def fetch(url: str) -> tuple[bytes, dict[str, Any]]:
    """Read an official response with bounded retries and retain HTTP provenance."""
    for attempt in range(3):
        try:
            request = Request(url, headers={"User-Agent": AGENT, "Accept-Encoding": "identity"})
            with urlopen(request, timeout=120) as response:
                raw = response.read(MAX_BYTES + 1)
                if len(raw) > MAX_BYTES or not raw:
                    raise ValueError(f"Unexpected response size: {url}")
                if response.headers.get("Content-Encoding", "identity") != "identity":
                    raise ValueError("Unexpected content encoding")
                return raw, {
                    "url": url,
                    "response_url": response.geturl(),
                    "retrieved_utc": datetime.now(UTC).isoformat(),
                    "http_last_modified": response.headers.get("Last-Modified"),
                    "http_etag": response.headers.get("ETag"),
                    "content_type": response.headers.get("Content-Type"),
                }
        except HTTPError as exc:
            if exc.code != 429 and not 500 <= exc.code < 600:
                raise
            if attempt == 2:
                raise
        except (URLError, TimeoutError, ConnectionError):
            if attempt == 2:
                raise
        time.sleep(2**attempt)
    raise RuntimeError("Unreachable retry state")


def finite_number(value: Any) -> float:
    """Reject booleans, malformed and nonfinite observations."""
    if type(value) not in (int, float):
        raise ValueError(f"Non-numeric observation: {value!r}")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"Invalid observation: {value!r}")
    return result


def nonnegative(value: Any) -> float:
    """Reject negative values for measures that cannot be signed."""
    result = finite_number(value)
    if result < 0:
        raise ValueError(f"Invalid observation: {value!r}")
    return result


def coverage(
    values: dict[tuple[str, int], float | None],
    countries: tuple[str, ...] = COUNTRIES,
) -> dict[str, Any]:
    """Distinguish explicitly missing observations from absent keys and zeros."""
    counts: dict[str, Any] = {}
    for country in countries:
        present = {t: v for (c, t), v in values.items() if c == country}
        observed = sorted(t for t, v in present.items() if v is not None)
        counts[country] = {
            "requested": len(YEARS),
            "records": len(present),
            "observed": len(observed),
            "explicit_nulls": sum(v is None for v in present.values()),
            "absent": len(YEARS) - len(present),
            "first_observed": observed[0] if observed else None,
            "last_observed": observed[-1] if observed else None,
        }
    return counts


def validate_wdi(
    raw: bytes, indicator: str, *,
    countries: tuple[str, ...] = COUNTRIES,
    required: tuple[str, ...] = LEGACY_REQUIRED,
) -> tuple[str, dict[str, Any]]:
    """Validate WDI source, pagination, indicator, natural keys and observations."""
    payload = json.loads(raw)
    if not isinstance(payload, list) or len(payload) != 2:
        raise ValueError(f"Unexpected WDI response: {indicator}")
    header, rows = payload
    if not isinstance(header, dict) or not isinstance(rows, list) or not rows:
        raise ValueError("Empty or malformed WDI response")
    if (str(header.get("sourceid")) != "2" or int(header["page"]) != 1
            or int(header["pages"]) != 1 or int(header["total"]) != len(rows)):
        raise ValueError("WDI source or pagination mismatch")
    stamp = header.get("lastupdated")
    if not isinstance(stamp, str) or not stamp:
        raise ValueError("WDI source update stamp is missing")
    # Validate that the source stamp is a calendar date, not a local download date.
    datetime.strptime(stamp, "%Y-%m-%d")
    values: dict[tuple[str, int], float | None] = {}
    for row in rows:
        country = row["countryiso3code"]
        year = int(row["date"])
        key = (country, year)
        if (row["indicator"]["id"] != indicator or country not in countries
                or year not in YEARS or key in values):
            raise ValueError(f"Unexpected or duplicate WDI row: {indicator}/{key}")
        value = row["value"]
        validator = finite_number if indicator in WDI_SIGNED else nonnegative
        values[key] = None if value is None else validator(value)
    result = coverage(values, countries)
    if any(result[c]["observed"] == 0 for c in required):
        raise ValueError(f"No required country coverage: {indicator}/{required}")
    return stamp, result


def validate_wdi_metadata(raw: bytes, indicator: str) -> dict[str, Any]:
    """Preserve provider identity and definitions, not an inferred series label."""
    payload = json.loads(raw)
    if not isinstance(payload, list) or len(payload) != 2 or not isinstance(payload[1], list):
        raise ValueError("Unexpected WDI indicator metadata response")
    rows = payload[1]
    if len(rows) != 1 or rows[0]["id"] != indicator or str(rows[0]["source"]["id"]) != "2":
        raise ValueError(f"Unexpected WDI indicator metadata: {indicator}")
    row = rows[0]
    if not row.get("sourceOrganization") or not row.get("sourceNote"):
        raise ValueError(f"Missing WDI provider metadata: {indicator}")
    return {"name": row["name"], "source_organization": row["sourceOrganization"]}


def validate_oecd(
    raw: bytes, *,
    countries: tuple[str, ...] = COUNTRIES,
    required_countries: tuple[str, ...] = LEGACY_REQUIRED,
) -> dict[str, Any]:
    """Validate one measure/country/year cell in the selected MSTI dataflow.

    Raw SDMX observation flags and the original labels remain in the CSV.
    No invented release stamp is attached when the service supplies none.
    """
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    required = {"STRUCTURE_ID", "REF_AREA", "FREQ", "MEASURE", "UNIT_MEASURE",
                "PRICE_BASE", "TRANSFORMATION", "TIME_PERIOD", "OBS_VALUE"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError(f"Unexpected MSTI CSV dimensions: {reader.fieldnames}")
    by_measure: dict[str, dict[tuple[str, int], float | None]] = {
        measure: {} for measure in OECD_MEASURES
    }
    structures: set[str] = set()
    dimension_pairs: dict[str, set[tuple[str, str]]] = {m: set() for m in OECD_MEASURES}
    flags: dict[str, int] = {}
    labels: dict[str, set[str]] = {measure: set() for measure in OECD_MEASURES}
    for row in reader:
        country, measure, year = row["REF_AREA"], row["MEASURE"], int(row["TIME_PERIOD"])
        if (country not in countries or measure not in OECD_MEASURES or year not in YEARS
                or row["FREQ"] != "A" or row["UNIT_MEASURE"] != "PT_B1GQ"
                or row["PRICE_BASE"] not in ("V", "_Z") or row["TRANSFORMATION"] != "_Z"):
            raise ValueError(f"Unexpected MSTI cell: {country}/{measure}/{year}")
        structure = row["STRUCTURE_ID"]
        if "DF_MSTI(1.3)" not in structure:
            raise ValueError(f"Unexpected MSTI dataflow: {structure}")
        structures.add(structure)
        dimension_pairs[measure].add((row["PRICE_BASE"], row["TRANSFORMATION"]))
        label = row.get("Measure", "")
        if label:
            labels[measure].add(label)
            expected = OECD_MEASURES[measure]
            if expected not in label.upper() and (
                ("business enterprise" if measure == "B" else "gross domestic") not in label.lower()
            ):
                raise ValueError(f"MSTI measure label mismatch: {measure}/{label}")
        key = (country, year)
        values = by_measure[measure]
        if key in values:
            raise ValueError(f"Duplicate MSTI natural key: {measure}/{key}")
        obs = row["OBS_VALUE"].strip()
        values[key] = None if obs == "" else nonnegative(float(obs))
        flag = row.get("OBS_STATUS", "") or "(blank)"
        flags[flag] = flags.get(flag, 0) + 1
    if len(structures) != 1:
        raise ValueError("Empty or mixed-version MSTI response")
    if any(len(pairs) != 1 for pairs in dimension_pairs.values()):
        raise ValueError("Mixed price or transformation dimensions within an MSTI measure")
    counts = {measure: coverage(values, countries) for measure, values in by_measure.items()}
    for measure, country_counts in counts.items():
        if any(country_counts[c]["observed"] == 0 for c in required_countries):
            raise ValueError(f"No required country coverage: {measure}/{required_countries}")
    return {
        "structure_id": next(iter(structures)),
        "measure_labels": {k: sorted(v) for k, v in labels.items()},
        "price_base_transformation": {k: sorted(v) for k, v in dimension_pairs.items()},
        "coverage": counts,
        "observation_status_counts": flags,
    }


def save(folder: Path, filename: str, raw: bytes, info: dict[str, Any],
         **extra: Any) -> dict[str, Any]:
    """Write exact bytes and a checksum record to a temporary candidate folder."""
    (folder / filename).write_bytes(raw)
    return {
        "path": filename,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        **info,
        **extra,
    }


def acquire_wdi(
    folder: Path, *,
    countries: tuple[str, ...] = COUNTRIES,
    required: tuple[str, ...] = LEGACY_REQUIRED,
    indicators: dict[str, str] | None = None,
) -> list[dict[str, Any]]:
    """Acquire each missing WDI indicator once, with its source metadata."""
    records: list[dict[str, Any]] = []
    country_key = ";".join(countries)
    stamps: set[str] = set()
    for indicator, measure in (WDI if indicators is None else indicators).items():
        meta_url = f"{WB_BASE}/indicator/{indicator}?format=json&source=2"
        meta, meta_info = fetch(meta_url)
        provider = validate_wdi_metadata(meta, indicator)
        records.append(save(folder, f"{indicator}.metadata.json", meta, meta_info,
                            indicator=indicator, **provider))
        query = urlencode({"format": "json", "source": 2, "date": f"{START}:{END}",
                           "per_page": 1000, "page": 1})
        url = f"{WB_BASE}/country/{country_key}/indicator/{indicator}?{query}"
        raw, info = fetch(url)
        # Nominal world manufacturing output is needed for global shares.
        required_series = required
        if indicator == "NV.IND.MANF.CD" and "WLD" in countries:
            required_series = tuple(dict.fromkeys((*required, "WLD")))
        stamp, counts = validate_wdi(
            raw, indicator, countries=countries, required=required_series,
        )
        stamps.add(stamp)
        signed_audit = {}
        if indicator in WDI_SIGNED:
            signed_audit["negative_observations"] = sum(
                row["value"] is not None and row["value"] < 0
                for row in json.loads(raw)[1]
            )
        records.append(save(folder, f"{indicator}.json", raw, info, indicator=indicator,
                            measure=measure, source_updated=stamp, coverage=counts,
                            **provider, **signed_audit))
    if len(stamps) != 1:
        raise ValueError("WDI release changed during acquisition; do not combine vintages")
    return records


def acquire_oecd(
    folder: Path, *,
    countries: tuple[str, ...] = COUNTRIES,
    required: tuple[str, ...] = LEGACY_REQUIRED,
) -> list[dict[str, Any]]:
    """Acquire the OECD GERD/BERD percent-GDP slice in one response."""
    # Match the version 1.3 Data Explorer GDP-percentage query. The two
    # trailing dimensions are left unfiltered; validation rejects mixed or
    # unsupported dimensions, rather than silently selecting a series.
    key = "+".join(countries) + ".A.B+G.PT_B1GQ.."
    query = urlencode({"startPeriod": START, "endPeriod": END,
                       "format": "csvfilewithlabels",
                       "dimensionAtObservation": "AllDimensions"})
    url = f"{OECD_BASE}/data/{OECD_FLOW}/{key}?{query}"
    raw, info = fetch(url)
    checked = validate_oecd(raw, countries=countries, required_countries=required)
    return [save(folder, "msti_gerd_berd_pct_gdp.csv", raw, info,
                 dataset="DSD_MSTI@DF_MSTI", **checked)]


def validate_triadic(raw: bytes) -> dict[str, Any]:
    """Audit the OECD MSTI inventor-origin triadic patent family selection.

    Fractional values are retained; the provider's EU aggregate remains
    separate from member observations. Reject ambiguous transformation
    dimensions rather than choosing an arbitrary series.
    """
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    required = {
        "STRUCTURE_ID", "REF_AREA", "FREQ", "MEASURE", "UNIT_MEASURE",
        "PRICE_BASE", "TRANSFORMATION", "TIME_PERIOD", "OBS_VALUE", "UNIT_MULT",
    }
    if not required.issubset(reader.fieldnames or []):
        raise ValueError(f"Unexpected triadic CSV dimensions: {reader.fieldnames}")
    values: dict[tuple[str, int], float | None] = {}
    transformations: set[str] = set()
    flags: dict[str, int] = {}
    structures: set[str] = set()
    for row in reader:
        country, year = row["REF_AREA"], int(row["TIME_PERIOD"])
        key = (country, year)
        if (
            country not in OECD_OUTPUT_COUNTRIES or year not in YEARS
            or row["FREQ"] != "A" or row["MEASURE"] != TRIADIC_MEASURE
            or row["UNIT_MEASURE"] != "PATN" or row["PRICE_BASE"] != "_Z"
            or row["UNIT_MULT"] != "0"
            or row["STRUCTURE_ID"] != "OECD.STI.STP:DSD_MSTI@DF_MSTI(1.3)"
        ):
            raise ValueError(f"Unexpected triadic observation: {key}")
        if key in values:
            raise ValueError(f"Duplicate triadic observation: {key}")
        label = row.get("Measure", "")
        if label and "triadic patent famil" not in label.lower():
            raise ValueError(f"Unexpected triadic measure label: {label}")
        transformations.add(row["TRANSFORMATION"])
        structures.add(row["STRUCTURE_ID"])
        value = row["OBS_VALUE"].strip()
        values[key] = None if not value else nonnegative(float(value))
        flag = row.get("OBS_STATUS", "") or "(blank)"
        flags[flag] = flags.get(flag, 0) + 1
    if len(structures) != 1 or transformations != {"_Z"}:
        raise ValueError("Empty or incompatible triadic series")
    counts = coverage(values, OECD_OUTPUT_COUNTRIES)
    # EU aggregate availability is audited, not assumed. If absent, later
    # analysis must verify the counting rule and complete member coverage.
    if any(counts[c]["observed"] == 0 for c in ("CHN", "USA", "PRT")):
        raise ValueError("Missing core triadic patent coverage")
    return {
        "structure_id": next(iter(structures)),
        "measure": TRIADIC_MEASURE,
        "unit": "PATN",
        "transformation": "_Z",
        "coverage": counts,
        "observation_status_counts": flags,
    }


def acquire_triadic(folder: Path) -> list[dict[str, Any]]:
    """Retrieve the published MSTI triadic patent family indicator only."""
    key = "+".join(OECD_OUTPUT_COUNTRIES) + ".A.P_TRIAD.PATN._Z._Z"
    query = urlencode({
        "startPeriod": START, "endPeriod": END, "format": "csvfilewithlabels",
        "dimensionAtObservation": "AllDimensions",
    })
    url = f"{OECD_BASE}/data/{OECD_FLOW}/{key}?{query}"
    raw, info = fetch(url)
    return [save(folder, "msti_triadic_patent_families.csv", raw, info,
                 dataset="DSD_MSTI@DF_MSTI", **validate_triadic(raw))]


def acquire(provider: str, output: Path, *, scope: str = "convergence") -> None:
    """Publish a complete local candidate folder only after all checks pass."""
    if output.exists():
        raise FileExistsError(output)
    if provider not in {"wdi", "oecd"}:
        raise ValueError(f"Unknown provider: {provider}")
    if scope not in SCOPES:
        raise ValueError(f"Unknown acquisition scope: {scope}")
    if scope == "european-paradox-market" and provider != "wdi":
        raise ValueError("The market-outcomes scope supports only WDI")
    countries = COUNTRIES
    if scope == "european-paradox":
        countries = WDI_SUPPLEMENT if provider == "wdi" else OECD_SUPPLEMENT
    if scope == "european-paradox-output":
        countries = WDI_OUTPUT_COUNTRIES if provider == "wdi" else OECD_OUTPUT_COUNTRIES
    if scope == "european-paradox-market":
        countries = WDI_MARKET_COUNTRIES
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".innovation-candidate-", dir=output.parent) as tmp:
        stage = Path(tmp) / "snapshot"
        stage.mkdir()
        if scope == "convergence":
            files = acquire_wdi(stage) if provider == "wdi" else acquire_oecd(stage)
        elif scope == "european-paradox-market":
            files = acquire_wdi(
                stage, countries=countries, required=("CHN", "USA", "PRT"),
                indicators=WDI_MARKET,
            )
        elif scope == "european-paradox-output":
            if provider == "wdi":
                files = acquire_wdi(
                    stage, countries=countries, required=("CHN", "USA", "PRT"),
                    indicators=WDI_PUBLICATIONS,
                )
            else:
                files = acquire_triadic(stage)
        elif provider == "wdi":
            # The published EU aggregate may be absent for some WDI indicators.
            # Require China; audit every other requested country's coverage.
            files = acquire_wdi(stage, countries=countries, required=("CHN",))
        else:
            files = acquire_oecd(stage, countries=countries, required=("CHN", "EU27_2020"))
        manifest = {
            "schema_version": 1,
            "status": "candidate-not-canonical",
            "proposal": (
                "https://github.com/DiogoRibeiro7/data/issues/366"
                if scope == "convergence"
                else "https://github.com/DiogoRibeiro7/medium-research-lab/pull/79"
            ),
            "publisher": "World Bank" if provider == "wdi" else "OECD",
            "reuse_policy": WB_TERMS if provider == "wdi" else OECD_TERMS,
            "countries": list(countries),
            "scope": scope,
            "start": START,
            "end": END,
            "files": files,
            "review_required": True,
        }
        if scope == "european-paradox":
            manifest["complements"] = (
                "world-bank-wdi-innovation-convergence-2026-12-07"
                if provider == "wdi" else "oecd-msti-innovation-convergence-2026-12-07"
            )
            if provider == "wdi":
                stamps = {record["source_updated"] for record in files if "source_updated" in record}
                manifest["previous_wdi_release"] = PREVIOUS_WDI_RELEASE
                # A changed release is a valid candidate, not an accepted
                # continuation of the earlier snapshot.
                manifest["matches_previous_wdi_release"] = stamps == {PREVIOUS_WDI_RELEASE}
            else:
                manifest["omitted_msti_members"] = ["CYP", "MLT"]
                manifest["vintage_review_required"] = True
        if scope == "european-paradox-output":
            manifest["measurement"] = (
                "Fractional science and engineering publication counts from WDI/NSF"
                if provider == "wdi"
                else "Triadic patent families by inventor residence; international filing selection"
            )
            manifest["interpretation_limits"] = (
                ["Publication quantity is not citation impact or discovery quality.",
                 "Review the NSF field selection, attribution and EU aggregation."]
                if provider == "wdi"
                else ["Triadic families select inventions protected in EPO, JPO and USPTO.",
                      "This is not all patents or a complete PCT series.",
                      "Review counting convention, recent-year lag and source-specific rights."]
            )
            manifest["vintage_review_required"] = True
        if scope == "european-paradox-market":
            manifest["measurement"] = (
                "Manufacturing output, cross-border IP charges and high-technology export composition"
            )
            manifest["reuse_existing"] = [
                "world-bank-wdi-gdp-resilience-2026-11-26",
                "world-bank-wdi-european-paradox-2026-12-09",
            ]
            manifest["interpretation_limits"] = [
                "Constant-dollar manufacturing measures real growth, not PPP levels.",
                "Nominal world shares require a common year, valuation and observed world denominator.",
                "Keep the provider EU aggregate separate from national totals.",
                "Cross-border IP receipts and payments are licensing proxies, not total innovation sales.",
                "Multinational ownership, intragroup licensing and tax structures affect IP charges.",
                "High-tech exports are gross trade, not domestic value added or technological ownership.",
                "Do not average national export shares or sum intra-EU flows as external EU trade.",
                "No direct harmonised innovation-sales or adoption series is established by this scope.",
                "Missing observations and signed BoP corrections are preserved.",
                "Reuse existing GDP and population denominators only after vintage review.",
            ]
            manifest["vintage_review_required"] = True
        (stage / "manifest.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        stage.rename(output)


def main() -> None:
    """Execute only an explicitly selected provider acquisition."""
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--provider", choices=("wdi", "oecd"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--scope", choices=SCOPES, default="convergence")
    args = parser.parse_args()
    acquire(args.provider, args.output, scope=args.scope)
    print(f"Candidate saved to {args.output}; canonical review required.")


if __name__ == "__main__":
    main()
