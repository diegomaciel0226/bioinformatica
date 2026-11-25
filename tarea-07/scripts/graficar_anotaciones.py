"""Grafica los términos de consecuencia más frecuentes en las variantes candidatas."""
import argparse
from collections import Counter
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("tabla", type=Path)
parser.add_argument("png", type=Path)
args = parser.parse_args()
with args.tabla.open(newline="") as source:
    variants = list(csv.DictReader(source))
counters = {}
for tool in ("SnpEff", "VEP"):
    counters[tool] = Counter(term.removesuffix("_variant") for row in variants
                             for term in set(row[f"{tool}_consecuencias"].split(";")) if term)
if "intergenic_region" in counters["SnpEff"]:
    counters["SnpEff"]["intergenic"] += counters["SnpEff"].pop("intergenic_region")
common = sum(counters.values(), Counter()).most_common(8)
terms = [term for term, _ in reversed(common)]
fig, ax = plt.subplots(figsize=(10, 4.8), layout="constrained")
for name, position, color in (("SnpEff", -0.19, "#285b75"), ("VEP", 0.19, "#bc5b38")):
    ax.barh([i + position for i in range(len(terms))], [counters[name][term] for term in terms],
            height=0.36, label=name, color=color)
ax.set(yticks=range(len(terms)), yticklabels=[term.replace("_", " ") for term in terms],
       xlabel="Número de variantes con el término", title=f"Consecuencias en {len(variants):,} alelos candidatos")
ax.legend()
fig.savefig(args.png, dpi=170)
print(f"Alelos: {len(variants)}")
print(f"SnpEff y VEP comparten al menos un término SO: {sum(bool(row['SO_compartidos']) for row in variants)}")
