"""Respuestas artificiales de Entrez para probar paginación y salida local."""
import csv
import json
from pathlib import Path
import tempfile
import unittest

from Bio import SeqIO

from ncbi_eutilities import Entrez, EntrezError, run
from validar_resultados import validate

GENE_XML = """<Entrezgene-Set><Entrezgene>
<Gene-track_geneid>7157</Gene-track_geneid>
<Gene-ref_locus>TP53</Gene-ref_locus>
<Org-ref_taxname>Homo sapiens</Org-ref_taxname>
</Entrezgene></Entrezgene-Set>"""


class Fixture:
    def __init__(self):
        self.sequence_offsets = []

    def __call__(self, utility, method="GET", **params):
        db = params["db"]
        if utility == "esearch":
            return json.dumps({"esearchresult": {"count": 1, "idlist": ["7157"]}})
        if utility == "epost":
            assert method == "POST"
            return "<ePostResult><WebEnv>FIXTURE</WebEnv><QueryKey>1</QueryKey></ePostResult>"
        if utility == "elink":
            return json.dumps({"linksets": [{"linksetdbs": [
                {"dbto": db, "links": ["11", "23", "23", "45"]}]}]})
        if db == "gene":
            assert params.get("id") == "7157" or params.get("WebEnv") == "FIXTURE"
            return GENE_XML
        assert utility == "efetch" and params["query_key"] == "1"
        offset = params["retstart"]
        self.sequence_offsets.append((db, offset))
        records = {
            "nuccore": (">NM_111111.1\nAACT\n", ">NR_111111.1\nACTA\n", ">XM_111111.1\nCCTA\n"),
            "protein": (">NP_111111.1\nPAQ\n", ">ABC111111.1\nLFA\n", ">XP_111111.1\nMST\n"),
        }
        return records[db][offset]


class TestEntrez(unittest.TestCase):
    def test_contact_required(self):
        for address in ("", "sin-arroba", "tu_correo@ejemplo.com"):
            with self.subTest(address=address), self.assertRaises(EntrezError):
                Entrez(address)

    def test_full_pipeline(self):
        api = Fixture()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            run(api, out, page_size=1)
            self.assertEqual(api.sequence_offsets, [
                (db, n) for db in ("nuccore", "protein") for n in range(3)])
            for filename, n in (("tp53_mrna.fasta", 2), ("tp53_proteins.fasta", 3),
                                ("tp53_proteins_refseq.fasta", 2)):
                with (out / filename).open() as handle:
                    self.assertEqual(len(list(SeqIO.parse(handle, "fasta"))), n)
            prefix = out / "tp53_gene_mrna_protein_table"
            with prefix.with_suffix(".tsv").open() as handle:
                tsv = list(csv.DictReader(handle, delimiter="\t"))
            with prefix.with_suffix(".csv").open() as handle:
                self.assertEqual(tsv, list(csv.DictReader(handle)))
            self.assertEqual(len(tsv), 4)
            self.assertTrue(all(row["GeneID"] == "7157" for row in tsv))
            self.assertEqual(validate(out), (2, 3, 2, 4))
            with prefix.with_suffix(".csv").open("a") as handle:
                handle.write("7157,NM_111111.1,NP_111111.1\n")
            with self.assertRaises(ValueError):
                validate(out)
