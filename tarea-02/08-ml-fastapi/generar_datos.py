"""Genera recorridos ficticios para demostrar una regresión reproducible."""
import argparse
import csv
import math
from pathlib import Path
from random import Random

SEMILLA_DATOS = 2026112802
N_VIAJES = 800


def generar(ruta: Path) -> None:
    rng = Random(SEMILLA_DATOS)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", newline="", encoding="utf-8") as salida:
        writer = csv.writer(salida, lineterminator="\n")
        writer.writerow(("viaje_id", "distancia_km", "ascenso_m", "lluvia_mm_h", "paradas", "duracion_minutos"))
        for i in range(1, N_VIAJES + 1):
            distancia = round(rng.uniform(0.5, 25), 2)
            ascenso = round(min(600, distancia * rng.uniform(2, 20) + rng.uniform(0, 60)), 1)
            lluvia = 0 if rng.random() < 0.65 else round(rng.uniform(0.2, 12), 1)
            paradas = rng.randint(0, 18)
            minutos = (4.2 + 3.1 * distancia + 0.052 * ascenso + 0.72 * lluvia
                       + 0.78 * paradas + 0.42 * math.sqrt(distancia) + rng.gauss(0, 3.2))
            writer.writerow((f"V{i:04d}", distancia, ascenso, lluvia, paradas, round(max(1, minutos), 2)))
    print(f"{N_VIAJES} recorridos sintéticos generados con semilla {SEMILLA_DATOS}: {ruta}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=Path("data/viajes_sinteticos.csv"))
    generar(parser.parse_args().salida)
