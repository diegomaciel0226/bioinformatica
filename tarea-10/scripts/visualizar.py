"""Grafica profundidad y variantes producidas por el pipeline."""
import gzip
import sys
from statistics import mean
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sample, depth_file, vcf, depth_png, variant_png = sys.argv[1:]
with Path(depth_file).open() as depths:
    position, depth = zip(*[(int(pos), int(dp)) for _, pos, dp in
                            (row.rstrip().split("\t") for row in depths)])
fig, ax = plt.subplots(figsize=(9, 3.2), layout="constrained")
ax.plot(position, depth, color="#176d92", linewidth=0.7)
ax.axhline(mean(depth), color="#b44332", linestyle="--", label=f"Media: {mean(depth):.2f}×")
ax.set(title=f"Cobertura de {sample}", xlabel="Posición (pb)", ylabel="Profundidad")
ax.legend()
fig.savefig(depth_png, dpi=150)
plt.close(fig)

variants = []
with gzip.open(vcf, "rt") as source:
    for line in source:
        if not line.startswith("#"):
            _, pos, _, ref, alt, _, _, info, *_ = line.rstrip().split("\t")
            fields = dict(token.split("=", 1) for token in info.split(";") if "=" in token)
            dp = None if fields.get("DP", ".") == "." else int(fields["DP"])
            variants.append((int(pos), ref, alt, dp))
fig, ax = plt.subplots(figsize=(9, 3.2), layout="constrained")
for pos, ref, alt, dp in variants:
    if dp is not None:
        ax.bar(pos, dp, width=75, color="#b56328")
        ax.annotate(f"{ref}>{alt} ({pos:,})", (pos, dp), xytext=(0, 5),
                    textcoords="offset points", ha="center")
    else:
        ax.axvline(pos, linestyle=":", label=f"{ref}>{alt} ({pos:,}); DP ausente")
if not variants:
    ax.text(0.5, 0.5, "Sin variantes detectadas", transform=ax.transAxes, ha="center")
if any(dp is None for _, _, _, dp in variants):
    ax.legend()
ax.set(title=f"Variantes detectadas en {sample}", xlabel="Posición (pb)", ylabel="DP de VCF",
       xlim=(0, max(position)))
ax.margins(y=0.2)
fig.savefig(variant_png, dpi=150)
plt.close(fig)
print(f"{sample}: profundidad media {mean(depth):.3f}×; variantes {variants}")
