import csv
from pathlib import Path

with Path("resultado.csv").open(newline="", encoding="utf-8") as archivo:
    edades = [int(fila["edad"]) for fila in csv.DictReader(archivo)]

print("Edades:", edades)
print("Edad promedio:", sum(edades) / len(edades))
