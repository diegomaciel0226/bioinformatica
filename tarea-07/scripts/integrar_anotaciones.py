"""Integra anotaciones a nivel de alelo normalizado y conserva campos ausentes."""
import argparse
from collections import defaultdict
import csv
from pathlib import Path
import re

KEY = ("CHROM", "POS", "REF", "ALT")
BASE = (*KEY, "QUAL", "FILTER", "AF")
EXTERNAL = ("gnomAD_AF", "CADD_PHRED", "REVEL")
EXTERNAL_SOURCES = ("gnomAD_fuente", "CADD_fuente", "REVEL_fuente")
FIELDS = (*BASE, "ANN", "SnpEff_consecuencias", "SnpEff_genes", "SnpEff_transcritos",
          "CSQ", "VEP_consecuencias", "VEP_genes", "VEP_transcritos", "SO_compartidos",
          "ClinVar_CLNSIG", "ClinVar_revision", "ClinVar_ID", *EXTERNAL, *EXTERNAL_SOURCES)
ANN = (*KEY, "ANN")
VEP = (*KEY, "CSQ")
CLINVAR = (*KEY, "ClinVar_CLNSIG", "ClinVar_revision", "ClinVar_ID")


def tsv(path, columns=None):
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t", fieldnames=columns):
            if None in row or any(val is None for val in row.values()):
                raise ValueError(f"Fila incompleta en {path}: {row}")
            yield {key: val.strip() if val.strip() != "." else "" for key, val in row.items()}


def allele(row):
    chrom = row["CHROM"].removeprefix("chr")
    pos = int(row["POS"])
    ref, alt = row["REF"].upper(), row["ALT"].upper()
    if pos < 1 or not re.fullmatch(r"[ACGTN]+", ref) or not re.fullmatch(r"[ACGTN]+", alt):
        raise ValueError(f"Se esperaba un alelo pequeño normalizado: {row}")
    return chrom, str(pos), ref, alt


def joined(values):
    return ";".join(sorted(set(values) - {"", "."}))


def transcript_fields(annotations, symbol, feature):
    parsed = [item.split("|") for value in annotations for item in value.split(",") if value]
    consequences = {term for item in parsed for term in item[1].split("&")}
    return joined(consequences), joined(item[symbol] for item in parsed), joined(item[feature] for item in parsed)


def integrate(directory):
    records = {}
    duplicates = 0
    for row in tsv(directory / "variantes_base.tsv", BASE):
        key = allele(row)
        if key in records:
            if any(records[key][field] != row[field] for field in BASE if field not in KEY):
                raise ValueError(f"Registros base con métricas incompatibles para {key}.")
            duplicates += 1
            continue
        records[key] = dict(row, **dict(zip(KEY, key)))
    if not records:
        raise ValueError("La tabla base carece de candidatos.")
    extras = defaultdict(lambda: defaultdict(list))
    for file, columns in (("anotaciones_snpeff.tsv", ANN), ("anotaciones_vep.tsv", VEP),
                          ("clinvar_exportado.tsv", CLINVAR), ("predicciones.tsv", None)):
        path = directory / file
        if not path.exists():
            print(f"{file}: no disponible")
            continue
        matched = set()
        for row in tsv(path, columns):
            key = allele(row)
            if key in records:
                matched.add(key)
                for field in row.keys() - set(KEY):
                    if row[field]:
                        extras[key][field].append(row[field])
        print(f"{file}: {len(matched)} claves con coincidencia")
    for key, row in records.items():
        extra = extras[key]
        for field in ("ANN", "CSQ", *CLINVAR[4:], *EXTERNAL, *EXTERNAL_SOURCES):
            row[field] = joined(extra[field])
        for name, field, symbol, feature in (("SnpEff", "ANN", 3, 6), ("VEP", "CSQ", 3, 5)):
            values = transcript_fields(extra[field], symbol, feature)
            for tag, value in zip(("consecuencias", "genes", "transcritos"), values):
                row[f"{name}_{tag}"] = value
        effects = set(row["SnpEff_consecuencias"].replace("intergenic_region", "intergenic_variant").split(";"))
        row["SO_compartidos"] = joined(effects & set(row["VEP_consecuencias"].split(";")))
    print(f"{len(records)} alelos integrados; {duplicates} duplicados idénticos colapsados.")
    return list(records.values())


def export(path, rows, fields=FIELDS, delimiter=","):
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fields, extrasaction="ignore", delimiter=delimiter)
        writer.writeheader()
        writer.writerows(rows)


def prioritize(rows):
    # Ejercicio de la sección 21. Las ausencias o puntuaciones múltiples no permiten aplicar el criterio.
    candidates = []
    for row in rows:
        try:
            external_af = float(row["gnomAD_AF"])
            cadd = float(row["CADD_PHRED"])
        except ValueError:
            continue
        if 0 <= external_af < 0.01 and cadd >= 20:
            candidates.append((cadd, row))
    return [row for _, row in sorted(candidates, key=lambda item: -item[0])]


def choose_five(rows):
    """Prefiere coincidencias clínicas y consecuencias codificantes, con respaldo visible."""
    core = ("missense_variant", "synonymous_variant", "frameshift_variant", "stop_gained",
            "splice_acceptor_variant", "splice_donor_variant", "inframe_insertion", "inframe_deletion")
    return sorted(rows, key=lambda row: (
        bool(row["ClinVar_CLNSIG"]),
        any(term in row["VEP_consecuencias"] or term in row["SnpEff_consecuencias"] for term in core),
        bool(row["VEP_consecuencias"] and row["SnpEff_consecuencias"]),
    ), reverse=True)[:5]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("anotaciones", type=Path)
    args = parser.parse_args()
    directory = args.anotaciones
    rows = integrate(directory)
    export(directory / "tabla_interpretacion.csv", rows)
    export(directory / "candidatas.tsv", prioritize(rows), delimiter="\t")
    export(directory / "cinco_variantes.tsv", choose_five(rows), delimiter="\t")


if __name__ == "__main__":
    main()
