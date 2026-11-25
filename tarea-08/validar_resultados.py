"""Comprueba los resultados de TP53 y su correspondencia entre formatos."""
import argparse
import csv
from itertools import product
from pathlib import Path
import xml.etree.ElementTree as ET

from Bio import SeqIO

from ncbi_eutilities import GENE_ID, check_gene

TABLE = "tp53_gene_mrna_protein_table"
HEADER = ["GeneID", "mRNA_accession", "protein_accession"]


def read_fasta(path):
    records = {}
    with path.open(encoding="utf-8") as handle:
        for record in SeqIO.parse(handle, "fasta"):
            if not record.seq or record.id in records:
                raise ValueError(f"{path.name}: secuencia vacía o identificador duplicado.")
            records[record.id] = record.seq
    if not records:
        raise ValueError(f"{path.name}: FASTA vacío.")
    return records


def read_table(path, separator):
    with path.open(encoding="utf-8", newline="") as handle:
        rows = csv.reader(handle, delimiter=separator)
        if next(rows, None) != HEADER:
            raise ValueError(f"{path.name}: encabezado inesperado.")
        return [tuple(row) for row in rows]


def validate(directory):
    for filename in ("tp53_gene.xml", "tp53_gene_history.xml"):
        check_gene((directory / filename).read_text(encoding="utf-8"), GENE_ID)

    mrnas = read_fasta(directory / "tp53_mrna.fasta")
    proteins = read_fasta(directory / "tp53_proteins.fasta")
    refseq = read_fasta(directory / "tp53_proteins_refseq.fasta")
    if any(not acc.startswith(("NM_", "XM_")) for acc in mrnas):
        raise ValueError("El FASTA de mRNA contiene accesiones fuera de NM_/XM_.")
    expected_refseq = {acc: seq for acc, seq in proteins.items() if acc.startswith(("NP_", "XP_"))}
    if refseq != expected_refseq:
        raise ValueError("El FASTA de proteínas RefSeq difiere del subconjunto NP_/XP_ de proteínas.")

    rows = read_table(directory / f"{TABLE}.csv", ",")
    expected = set(product([GENE_ID], mrnas, refseq))
    if rows != read_table(directory / f"{TABLE}.tsv", "\t") or len(rows) != len(expected) or set(rows) != expected:
        raise ValueError("CSV y TSV deben contener exactamente el producto cartesiano de las accesiones RefSeq.")
    return len(mrnas), len(proteins), len(refseq), len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directorio", type=Path)
    args = parser.parse_args()
    try:
        mrnas, proteins, refseq, rows = validate(args.directorio)
    except (OSError, ValueError, ET.ParseError) as error:
        parser.exit(1, f"Error de validación: {error}\n")
    print(f"TP53 humano (Gene ID {GENE_ID}) verificado en dos XML.")
    print(f"{mrnas} mRNA, {proteins} proteínas totales, {refseq} proteínas RefSeq y {rows} filas coincidentes.")
