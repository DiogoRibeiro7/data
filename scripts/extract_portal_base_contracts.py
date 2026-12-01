"""Build a pseudonymised, column-reduced extract of the Portal BASE contract files (IMPIC, dados.gov.pt).

    python scripts/extract_portal_base_contracts.py --raw <dir with contratosYYYY.zip> --output <dir> \
        [--resources <dados.gov.pt dataset JSON>]

IMPIC publishes one JSON file per year (zipped) in the dados.gov.pt dataset "Contratos Públicos - Portal Base
- IMPIC - Contratos de 2012 a 2026" (id 66d72d488ca4b7cb2de28712). The files are 16-77 MB each, are replaced
every two weeks, and name the winning suppliers, some of whom are natural persons. The registry therefore
keeps no raw bytes: it keeps the URL, size, SHA-1 (as published) and SHA-256 of each raw file, and this
extract, in which

* suppliers are integer codes assigned in order of first appearance, reading the files from 2012 to 2026
  and each file in its own order, so the coding is reproducible from the same raw files;
* no supplier or bidder name, no contract description and no free-text observation is kept;
* buyers (public contracting entities) keep their tax number and name, except a buyer whose tax number is a
  person's, which gets the same kind of code, prefixed "P";
* the region of a supplier who is a person is left blank.

One gzipped CSV per file year, written deterministically (fixed gzip header), plus ``manifest.json``. The full files
need the streaming parser ``ijson`` (``pip install ijson``); without it each file is parsed in memory.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path

try:  # streaming parser for the full files (77 MB zipped, about 900 MB of JSON); optional for small inputs
    import ijson
except ImportError:  # pragma: no cover - exercised where ijson is absent, e.g. registry CI
    ijson = None

DATASET_ID = "66d72d488ca4b7cb2de28712"
DATASET_PAGE = "https://dados.gov.pt/pt/datasets/contratos-publicos-portal-base-impic-contratos-de-2012-a-2026/"

COLUMNS = [
    "contract_id", "file_year", "published", "signed", "award_decision", "closed",
    "procedure_raw", "regime_raw", "legal_basis", "direct_award_basis", "special_measures", "material_criteria",
    "centralised", "framework_agreement", "joint_purchase", "contract_types",
    "buyer_nif", "buyer_name", "buyer_nuts", "n_buyers",
    "supplier_code", "supplier_kind", "supplier_country", "supplier_nuts", "supplier_sme", "n_suppliers",
    "price", "base_price", "estimated_price", "effective_price", "status",
    "cpv", "n_cpv", "place", "n_places", "duration_days",
    "bidders", "proposals", "n_lots", "invited", "green", "occurrences",
]


def sha(path: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def text(v) -> str:
    if v is None:
        return ""
    s = str(v).replace("\r", " ").replace("\n", " ").strip()
    return re.sub(r"\s+", " ", s)


def num(v) -> str:
    if v is None or v == "":
        return ""
    try:
        x = float(v)
    except (TypeError, ValueError):
        return ""
    return repr(round(x, 2)) if x == x else ""


def kind(nif: str, country: str) -> str:
    if country and country not in ("PRT", "PT"):
        return "foreign"
    if not nif or not nif[0].isdigit():
        return "unknown"
    return {"1": "person", "2": "person", "3": "person", "5": "company", "6": "public"}.get(nif[0], "other")


class Coder:
    """Integer codes for tax numbers, in order of first appearance."""

    def __init__(self) -> None:
        self.codes: dict[str, int] = {}

    def __call__(self, nif: str) -> str:
        if not nif:
            return ""
        if nif not in self.codes:
            self.codes[nif] = len(self.codes)
        return str(self.codes[nif])


def row(c: dict, year: int, coder: Coder) -> list[str]:
    buyers = c.get("adjudicante") or []
    b0 = buyers[0] if buyers else {}
    sups = c.get("adjudicatarios") or []
    s0 = sups[0] if sups else {}
    s_nif = text(s0.get("nifEntContrato"))
    s_cty = text(s0.get("codPaisEntContrato"))
    s_kind = kind(s_nif, s_cty)
    b_nif = text(b0.get("nifEntContrato"))
    b_person = kind(b_nif, text(b0.get("codPaisEntContrato"))) == "person"
    for s in sups[1:]:
        coder(text(s.get("nifEntContrato")))  # keep codes reproducible for co-winners too
    cpvs = c.get("CPV") or []
    main = next((x for x in cpvs if text(x.get("CPVObjeto")).lower() == "principal"), cpvs[0] if cpvs else {})
    cpv = re.match(r"\d{8}", text(main.get("cpvID")))
    places = c.get("localExecucao") or []
    lots = c.get("Lotes") or []
    proposals = [x.get("NumPropostas") for x in lots if isinstance(x, dict) and x.get("NumPropostas") is not None]
    invited = c.get("entidadesConvidadas")
    types = c.get("tipoContrato") or []
    if isinstance(types, str):
        types = [types]
    return [
        text(c.get("idcontrato")), str(year), text(c.get("dataPublicacao")), text(c.get("dataCelebracaoContrato")),
        text(c.get("dataDecisaoAdjudicacao")), text(c.get("dataFechoContrato")),
        text(c.get("tipoprocedimento")), text(c.get("regime")), text(c.get("fundamentacao")),
        text(c.get("fundamentAjusteDireto")), text(c.get("TipoMEC")), text(c.get("CritMateriais")),
        text(c.get("ProcedimentoCentralizado")), "1" if text(c.get("numAcordoQuadro")) else "0", text(c.get("compraConjunta")),
        "; ".join(text(t) for t in types),
        f"P{coder(b_nif)}" if b_person else b_nif, "" if b_person else text(b0.get("descEntContrato")),
        text(b0.get("NUTsCod")), str(len(buyers)),
        coder(s_nif), s_kind, s_cty, "" if s_kind == "person" else text(s0.get("NUTsCod")),
        text(s0.get("adjudicatarioPME")), str(len(sups)),
        num(c.get("precoContratual")), num(c.get("precoBaseProcedimento")), num(c.get("precoEstimadoProc")),
        num(c.get("PrecoTotalEfetivo")), text(c.get("estadoContrato")),
        cpv.group(0) if cpv else "", str(len(cpvs)), text(places[0]) if places else "", str(len(places)),
        num(c.get("prazoExecucao")),
        str(len(c.get("concorrentes") or [])), str(int(sum(float(p) for p in proposals))) if proposals else "",
        str(len([x for x in lots if isinstance(x, dict)])),
        str(len(invited)) if isinstance(invited, list) else "", text(c.get("ContratEcologico")),
        "1" if c.get("ocorrencias") else "0",
    ]


def extract(raw: Path, output: Path, resources: Path | None) -> None:
    output.mkdir(parents=True, exist_ok=False)
    published = {}
    if resources is not None:
        meta = json.loads(resources.read_text(encoding="utf-8"))
        for r in meta["resources"]:
            published[r["title"]] = r
    coder = Coder()
    files = []
    for path in sorted(raw.glob("contratos[0-9][0-9][0-9][0-9].zip")):
        year = int(path.stem[-4:])
        zf = zipfile.ZipFile(path)
        (member,) = [i for i in zf.infolist() if i.filename.lower().endswith(".json")]
        buf = io.BytesIO()
        n = 0
        ids = set()
        dup = 0
        with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0, compresslevel=9) as gz:
            tw = io.TextIOWrapper(gz, encoding="utf-8", newline="")
            w = csv.writer(tw, lineterminator="\n")
            w.writerow(COLUMNS)
            with zf.open(member) as f:
                items = ijson.items(f, "item", use_float=True) if ijson is not None else json.load(f)
                for c in items:
                    r = row(c, year, coder)
                    dup += r[0] in ids
                    ids.add(r[0])
                    w.writerow(r)
                    n += 1
            tw.flush()
            tw.detach()
        out = output / f"contracts_{year}.csv.gz"
        out.write_bytes(buf.getvalue())
        pub = published.get(path.name, {})
        files.append({
            "year": year, "raw_file": path.name, "raw_member": member.filename,
            "raw_bytes": path.stat().st_size, "raw_sha256": sha(path, "sha256"), "raw_sha1": sha(path, "sha1"),
            "published_sha1": (pub.get("checksum") or {}).get("value"), "url": pub.get("url"),
            "published_last_modified": pub.get("last_modified"),
            "extract": out.name, "rows": n, "duplicate_ids_within_file": dup,
            "extract_bytes": out.stat().st_size, "extract_sha256": sha(out, "sha256"),
        })
        if pub and files[-1]["published_sha1"] != files[-1]["raw_sha1"]:
            raise ValueError(f"{path.name}: SHA-1 differs from the one published on dados.gov.pt")
    manifest = {
        "source": "IMPIC, Portal BASE, via dados.gov.pt", "dataset_id": DATASET_ID, "dataset_page": DATASET_PAGE,
        "columns": COLUMNS, "suppliers_coded": len(coder.codes), "files": files,
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--resources", type=Path)
    a = p.parse_args()
    extract(a.raw, a.output, a.resources)


if __name__ == "__main__":
    main()
