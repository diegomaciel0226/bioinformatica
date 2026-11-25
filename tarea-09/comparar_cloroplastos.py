"""Compara rbcL de Arabidopsis thaliana, Oryza nivara y Zea mays."""
import argparse
import csv
import os
from pathlib import Path
import subprocess

from Bio import Entrez, SeqIO
import pandas as pd

ROOT = Path(__file__).resolve().parent
COLUMNS = ("qseqid sseqid pident length qstart qend sstart send evalue bitscore "
           "qlen slen").split()


def get_record(acc, organism, size, sources, ncbi):
    if ncbi:
        with Entrez.esearch(db="nuccore", term=f"{acc}[Accession] AND chloroplast[Title]") as handle:
            ids = Entrez.read(handle)["IdList"]
        if not ids:
            raise ValueError(f"ESearch no encontró {acc}.")
        with Entrez.efetch(db="nuccore", id=acc, rettype="gb", retmode="text") as handle:
            record = SeqIO.read(handle, "genbank")
        with Entrez.efetch(db="nuccore", id=acc, rettype="fasta", retmode="text") as handle:
            fasta = SeqIO.read(handle, "fasta")
    else:
        with (sources / f"{acc}.embl").open() as text:
            record = SeqIO.read(text, "embl")
        with (sources / f"{acc}.fasta").open() as text:
            fasta = SeqIO.read(text, "fasta")

    # El nombre de la cabecera y el campo OS de EMBL pueden diferir.
    annotated_name = record.annotations["organism"]
    if record.id != acc or organism.split()[0] != annotated_name.split()[0]:
        raise ValueError(f"Registro inesperado para {acc}.")
    print(f"{acc}: encabezado {organism}; anotación {record.annotations['organism']}")
    if not fasta.id.endswith(acc) or fasta.seq != record.seq or len(record) != size:
        raise ValueError(f"FASTA incompatible con el EMBL/GenBank para {acc}.")
    return record


def subprocess_run(args, out):
    print(">", " ".join(map(str, args)), flush=True)
    subprocess.run(args, cwd=out, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT.parent / ".evidencias/tarea-09/fuentes-ena")
    parser.add_argument("--output", type=Path, default=ROOT.parent / ".evidencias/tarea-09/python")
    parser.add_argument("--ncbi", action="store_true", help="recupera los tres registros mediante E-utilities")
    args = parser.parse_args()
    if args.ncbi:
        email = os.environ.get("NCBI_EMAIL", "")
        if "@" not in email or email.endswith(("@ejemplo.com", "@example.com", ".example")):
            parser.error("Define NCBI_EMAIL con un correo real.")
        Entrez.email = email
        Entrez.tool = "bioinformatica_practica09_plantas"

    out = args.output.resolve()
    for folder in ("fasta", "blast", "db"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    records = []
    coordinates = {}
    with (ROOT / "cloroplastos.tsv").open() as manifest:
        for row in csv.DictReader(manifest, delimiter="\t"):
            acc = row["Accession"]
            record = get_record(acc, row["Organismo"], int(row["Longitud"]), args.input, args.ncbi)
            feature, = [f for f in record.features if f.type == "CDS" and f.qualifiers.get("gene") == ["rbcL"]]
            assert len(feature.location.parts) == 1
            start, end, strand = int(feature.location.start) + 1, int(feature.location.end), feature.location.strand
            coordinates[acc] = (start, end, strand)
            gene = feature.extract(record)
            gene.id = acc
            gene.description = ""
            SeqIO.write([gene], out / "fasta" / f"{acc}.fasta", "fasta")
            records.append(gene)
    SeqIO.write(records, out / "combined.fasta", "fasta")
    pd.DataFrame([(r.id, len(r), f"fasta/{r.id}.fasta") for r in records],
                 columns=["id", "longitud", "archivo"]).to_csv(out / "resumen_fasta.tsv", sep="\t", index=False)
    pd.DataFrame([(acc, start, end, "+" if strand == 1 else "-")
                  for acc, (start, end, strand) in coordinates.items()],
                 columns=["id", "inicio", "fin", "hebra"]).to_csv(out / "genes.tsv", sep="\t", index=False)
    subprocess_run(["makeblastdb", "-in", "combined.fasta", "-dbtype", "nucl", "-out", "db/cloroplastos"], out)

    tables = []
    for record in records:
        path = f"blast/{record.id}.tsv"
        subprocess_run(["blastn", "-task", "blastn", "-query", f"fasta/{record.id}.fasta",
                        "-db", "db/cloroplastos", "-evalue", "1e-20", "-max_hsps", "1",
                        "-outfmt", "6 " + " ".join(COLUMNS), "-out", path], out)
        tables.append(pd.read_csv(out / path, sep="\t", names=COLUMNS))
    hits = pd.concat(tables, ignore_index=True)
    hits.to_csv(out / "blast/juntos.tsv", sep="\t", index=False)
    hits = hits[hits.qseqid != hits.sseqid].sort_values(["qseqid", "sseqid"])
    assert len(hits) == 6
    identities = hits[["qseqid", "sseqid", "pident", "length"]].copy()
    identities.columns = ["query", "subject", "identidad_pct", "longitud_HSP"]
    identities["cobertura_query_pct"] = (100 * (hits.qend - hits.qstart).abs().add(1) / hits.qlen).map("{:.2f}".format)
    identities["clase"] = hits.pident.ge(95).map({True: "alta", False: "menor"})
    identities.to_csv(out / "similitudes.tsv", sep="\t", index=False)

    def genomic(acc, pos):
        start, end, strand = coordinates[acc]
        assert 1 <= pos <= end - start + 1
        return start + pos - 1 if strand == 1 else end - pos + 1

    mapping = [(r.qseqid, r.sseqid, genomic(r.qseqid, r.qstart), genomic(r.qseqid, r.qend),
                genomic(r.sseqid, r.sstart), genomic(r.sseqid, r.send), "rbcL")
               for r in hits.itertuples()]
    pd.DataFrame(mapping, columns=["query", "subject", "q_inicio_genoma", "q_fin_genoma",
                                   "s_inicio_genoma", "s_fin_genoma", "gen"]).to_csv(
        out / "mapeo.tsv", sep="\t", index=False)
    print(identities.to_string(index=False))


if __name__ == "__main__":
    main()
