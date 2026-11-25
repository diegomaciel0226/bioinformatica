"""Comprueba separación de alelos y preservación de ausencias."""
from pathlib import Path
import tempfile
import unittest

from integrar_anotaciones import integrate, prioritize


class TestIntegration(unittest.TestCase):
    def test_allele_join(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "variantes_base.tsv").write_text(
                "20\t123\tA\tC\t50\tPASS\t0.001\n20\t123\tA\tG\t50\tPASS\t0.002\n")
            (base / "clinvar_exportado.tsv").write_text(
                "chr20\t123\tA\tC\tUncertain_significance\tcriteria_provided\t42\n")
            (base / "anotaciones_snpeff.tsv").write_text(
                "20\t123\tA\tG\tG|missense_variant|MODERATE|GEN|G1|transcript|TX1\n")
            (base / "anotaciones_vep.tsv").write_text(
                "20\t123\tA\tG\tG|missense_variant|MODERATE|GEN|G1|TX1|coding|YES|1\n")
            (base / "predicciones.tsv").write_text(
                "CHROM\tPOS\tREF\tALT\tgnomAD_AF\tCADD_PHRED\tREVEL\n"
                "chr20\t123\tA\tG\t0\t24\t.\n")
            first, second = integrate(base)
            self.assertEqual(first["ClinVar_ID"], "42")
            self.assertEqual(first["CADD_PHRED"], "")
            self.assertEqual(second["ClinVar_ID"], "")
            self.assertEqual(second["gnomAD_AF"], "0")
            self.assertEqual(second["REVEL"], "")
            self.assertEqual(second["SO_compartidos"], "missense_variant")
            self.assertEqual(prioritize([first, second]), [second])
