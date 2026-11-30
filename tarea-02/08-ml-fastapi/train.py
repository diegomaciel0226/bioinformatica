"""Ajusta regresión Ridge y evalúa un conjunto de prueba separado."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from random import Random

import numpy as np

from modelo import LIMITES, VARIABLES, Ridge

ALFA = 1.0
SEMILLA_PARTICION = 9179


def cargar_datos(ruta: Path):
    with ruta.open(newline="", encoding="utf-8") as entrada:
        filas = list(csv.DictReader(entrada))
    ids = [fila["viaje_id"] for fila in filas]
    x = np.array([[float(fila[key]) for key in VARIABLES] for fila in filas])
    y = np.array([float(fila["duracion_minutos"]) for fila in filas])
    if len(ids) < 10 or len(set(ids)) != len(ids) or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("El dataset requiere viajes únicos y valores finitos")
    for i, key in enumerate(VARIABLES):
        lower, upper = LIMITES[key]
        if not np.all((lower <= x[:, i]) & (x[:, i] <= upper)):
            raise ValueError(f"Variable fuera del dominio: {key}")
    if np.any(y <= 0) or not np.array_equal(x[:, -1], np.floor(x[:, -1])):
        raise ValueError("Se esperan duraciones positivas y un número entero de paradas")
    return ids, x, y


def errores(observado, estimado):
    residuo = observado - estimado
    return {
        "mae_minutos": float(np.mean(np.abs(residuo))),
        "rmse_minutos": float(np.sqrt(np.mean(residuo ** 2))),
        "r2": float(1 - np.sum(residuo ** 2) / np.sum((observado - observado.mean()) ** 2)),
    }


def guardar_json(destino, datos):
    destino.write_text(json.dumps(datos, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def entrenar(dataset: Path, destino: Path) -> None:
    ids, x, y = cargar_datos(dataset)
    orden = list(range(len(ids)))
    Random(SEMILLA_PARTICION).shuffle(orden)
    corte = 4 * len(orden) // 5
    train, test = orden[:corte], orden[corte:]

    # Escalado y modelo se ajustan únicamente con las observaciones de entrenamiento.
    medias = x[train].mean(axis=0)
    escalas = x[train].std(axis=0)
    if np.any(escalas == 0):
        raise ValueError("Hay predictores constantes en entrenamiento")
    z_train = (x[train] - medias) / escalas
    intercepto = float(y[train].mean())
    penalizacion = ALFA * np.eye(len(VARIABLES))
    coef = np.linalg.solve(z_train.T @ z_train + penalizacion, z_train.T @ (y[train] - intercepto))

    destino.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(dataset.read_bytes()).hexdigest()
    guardar_json(destino / "modelo.json", {
        "formato": 1, "algoritmo": "ridge", "alfa": ALFA, "variables": VARIABLES,
        "intercepto": intercepto, "medias": medias.tolist(), "escalas": escalas.tolist(),
        "coeficientes": coef.tolist(), "sha256_dataset": digest,
    })

    # Evalúa el artefacto que realmente cargará FastAPI y un comparador ingenuo.
    modelo = Ridge.cargar(destino / "modelo.json")
    y_hat = np.array([modelo.predecir(dict(zip(VARIABLES, fila, strict=True))) for fila in x[test]])
    y_base = np.full(len(test), intercepto)
    metricas = {
        "filas": len(ids), "entrenamiento": len(train), "prueba": len(test), "semilla_particion": SEMILLA_PARTICION,
        "alfa": ALFA, "numpy": np.__version__, "sha256_dataset": digest, "sha256_modelo": modelo.sha256,
        "ridge": errores(y[test], y_hat), "base_media_entrenamiento": errores(y[test], y_base),
    }
    guardar_json(destino / "metricas.json", metricas)
    print(json.dumps(metricas, indent=2))
    print(f"Modelo guardado en {destino / 'modelo.json'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", type=Path, default=Path("data/viajes_sinteticos.csv"))
    parser.add_argument("--salida", type=Path, default=Path("modelo"))
    args = parser.parse_args()
    entrenar(args.datos, args.salida)
