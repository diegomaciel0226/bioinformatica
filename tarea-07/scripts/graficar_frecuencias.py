"""Resume AF de 1000 Genomes y grafica sólo frecuencias presentes."""
import sys
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

source, dest = map(Path, sys.argv[1:])
data = pd.read_csv(source, sep="\t", usecols=[6], header=None, names=range(7))[6]
freq = pd.to_numeric(data, errors="coerce")
freq = freq[freq.between(0, 1)]
if freq.empty:
    raise SystemExit("No hay frecuencias válidas que graficar.")
rare = int((freq < 0.01).sum())
print(f"AF válidas: {len(freq)}")
print(f"AF ausentes o fuera de rango: {len(data) - len(freq)}")
print(f"AF media: {freq.mean():.6f}")
print(f"AF mediana: {freq.median():.6f}")
print(f"AF mínima: {freq.min():.6f}")
print(f"AF máxima: {freq.max():.6f}")
print(f"AF < 0.01: {rare} ({100 * rare / len(freq):.2f}%)")

fig, (ax, extra) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
ax.hist(freq, bins=100, range=(0, 1), color="#285b75", log=True)
ax.axvline(0.01, color="#b84a35", linestyle="--", label="AF = 0.01")
ax.set(xlabel="AF alternativa", ylabel="Variantes (escala log)", title="Distribución en sitios retenidos")
ax.legend()
extra.hist(freq[freq < 0.01], bins=40, range=(0, 0.01), color="#3f866e")
extra.set(xlabel="AF alternativa", ylabel="Variantes", title="Detalle de variantes raras")
fig.savefig(dest, dpi=180)
