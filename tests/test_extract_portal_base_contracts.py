"""The Portal BASE extractor keeps the columns it promises and no names of suppliers, bidders or people."""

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

import extract_portal_base_contracts as ex  # noqa: E402

CONTRACT = {
    "idcontrato": "1", "tipoContrato": ["Aquisição de serviços"], "tipoprocedimento": "Ajuste Direto Regime Geral",
    "adjudicante": [{"nifEntContrato": "500000000", "descEntContrato": "Município de Exemplo", "codPaisEntContrato": "PRT", "NUTsCod": "PT11A"}],
    "adjudicatarios": [{"nifEntContrato": "212345678", "descEntContrato": "Maria Exemplo", "codPaisEntContrato": "PRT",
                        "NUTsCod": "PT11A", "adjudicatarioPME": "Sim"}],
    "dataPublicacao": "2024-02-01", "dataCelebracaoContrato": "2024-01-30", "precoContratual": 19990.0,
    "CPV": [{"cpvID": "79000000-4", "cpvdescricao": "Serviços", "CPVObjeto": "Principal"}],
    "localExecucao": ["Portugal, Porto, Exemplo"], "fundamentacao": "Artigo 20.º, n.º 1, alínea d) do Código dos Contratos Públicos",
    "precoBaseProcedimento": 20000.0, "PrecoTotalEfetivo": 0.0, "regime": "Código dos Contratos Públicos ( DL 111-B/2017 )",
    "concorrentes": ["212345678-Maria Exemplo"], "entidadesConvidadas": ["212345678-Maria Exemplo"],
    "Lotes": [{"NumPropostas": 1}], "objectoContrato": "Serviços prestados por Maria Exemplo", "Observacoes": "texto livre",
}
SECOND = dict(CONTRACT, idcontrato="2", adjudicante=[{"nifEntContrato": "123456789", "descEntContrato": "João Pessoa", "codPaisEntContrato": "PRT"}],
              adjudicatarios=[{"nifEntContrato": "509999999", "descEntContrato": "Empresa, Lda", "codPaisEntContrato": "PRT", "NUTsCod": "PT11C"}])


class Extract(unittest.TestCase):
    def run_extract(self):
        tmp = Path(tempfile.mkdtemp())
        raw = tmp / "raw"
        raw.mkdir()
        with zipfile.ZipFile(raw / "contratos2024.zip", "w") as z:
            z.writestr("Contratos2024.json", json.dumps([CONTRACT, SECOND], ensure_ascii=False))
        ex.extract(raw, tmp / "out", None)
        data = gzip.decompress((tmp / "out" / "contracts_2024.csv.gz").read_bytes()).decode("utf-8")
        return list(csv.DictReader(io.StringIO(data))), json.loads((tmp / "out" / "manifest.json").read_text()), data

    def test_columns_codes_and_counts(self):
        rows, manifest, _ = self.run_extract()
        self.assertEqual(list(rows[0]), ex.COLUMNS)
        self.assertEqual(manifest["files"][0]["rows"], 2)
        self.assertEqual(rows[0]["supplier_code"], "0")
        self.assertEqual(rows[0]["supplier_kind"], "person")
        self.assertEqual(rows[0]["supplier_nuts"], "")
        self.assertEqual(rows[0]["cpv"], "79000000")
        self.assertEqual((rows[0]["bidders"], rows[0]["proposals"], rows[0]["n_lots"], rows[0]["invited"]), ("1", "1", "1", "1"))
        # One code space for every coded tax number: the person-buyer of row 2 takes code 1, its supplier code 2.
        self.assertEqual(rows[1]["buyer_nif"], "P1")
        self.assertEqual(rows[1]["supplier_code"], "2")
        self.assertEqual(rows[1]["supplier_nuts"], "PT11C")

    def test_no_names_of_people_or_free_text(self):
        rows, _, data = self.run_extract()
        for needle in ("Maria", "João", "212345678", "123456789", "texto livre", "Empresa, Lda"):
            self.assertNotIn(needle, data)
        self.assertTrue(rows[1]["buyer_nif"].startswith("P"))
        self.assertEqual(rows[1]["buyer_name"], "")
        self.assertEqual(rows[0]["buyer_name"], "Município de Exemplo")

    def test_deterministic_bytes(self):
        _, a, _ = self.run_extract()
        _, b, _ = self.run_extract()
        self.assertEqual(a["files"][0]["extract_sha256"], b["files"][0]["extract_sha256"])


if __name__ == "__main__":
    unittest.main()
