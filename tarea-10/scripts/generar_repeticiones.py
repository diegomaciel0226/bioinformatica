"""Crea el conjunto de seis entradas del ejercicio de dos wildcards."""
from pathlib import Path

path = Path("data/repeticiones")
path.mkdir(parents=True, exist_ok=True)
for sample in ("A", "B", "C"):
    for replicate in (1, 2):
        (path / f"{sample}_rep{replicate}.txt").write_text("lectura1\nlectura2\nlectura3\n")
