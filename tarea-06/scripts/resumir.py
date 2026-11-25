"""Evalúa alelos exactos (sin exigir igualdad de genotipo) y tabula resultados."""
import csv
from pathlib import Path
from statistics import median


def count(path):
    with Path(path).open() as source:
        return sum(not line.startswith("#") for line in source)


fn, fp, tp, tp_calls = (count(f"comparacion/isec/{idx:04d}.vcf") for idx in range(4))
assert tp == tp_calls and tp + fn == 290, (fn, fp, tp, tp_calls)
assert tp + fp == count("resultados/variants.bed")
metrics = {
    "Verdad": tp + fn, "Llamadas": tp + fp, "TP": tp, "FP": fp, "FN": fn,
    "Precision": f"{tp / (tp + fp):.6f}", "Recall": f"{tp / (tp + fn):.6f}",
    "F1": f"{2 * tp / (2 * tp + fp + fn):.6f}",
}
with Path("comparacion/metricas.tsv").open("w") as out:
    print("Métrica\tValor", file=out)
    for key, value in metrics.items():
        print(key, value, sep="\t", file=out)

with Path("comparacion/contexto.tsv").open("w") as out:
    print("Contexto\tRegistros", file=out)
    print("Total", tp + fp, sep="\t", file=out)
    for context in ("exons", "genes", "targets", "repeats"):
        print(context, count(f"resultados/variants_{context}.vcf"), sep="\t", file=out)
    non_repeat = count("resultados/non_repeat_variants.vcf")
    assert non_repeat + count("resultados/variants_repeats.vcf") == tp + fp
    print("Fuera de repeticiones", non_repeat, sep="\t", file=out)

vafs = {}
with Path("resultados/evidencia_alelica.tsv").open() as source, Path(
        "resultados/vaf.tsv").open("w") as out:
    reader = csv.DictReader(source, delimiter="\t")
    print(*reader.fieldnames, "VAF", sep="\t", file=out)
    for row in reader:
        ad = row["AD"].split(",")
        value = ""
        if len(ad) == 2 and all(count.isdigit() for count in ad):
            ref, alt = map(int, ad)
            if ref + alt:
                value = f"{alt / (ref + alt):.6f}"
                vafs.setdefault(row["GT"], []).append(float(value))
        print(*row.values(), value, sep="\t", file=out)
with Path("resultados/resumen_vaf.tsv").open("w") as out:
    print("GT\tregistros\tVAF_mediana", file=out)
    for gt, values in sorted(vafs.items()):
        print(gt, len(values), f"{median(values):.6f}", sep="\t", file=out)
