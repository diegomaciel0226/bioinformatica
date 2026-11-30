"""Formato del modelo de inferencia y evaluación sin dependencias externas."""
import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path

LIMITES = {
    "distancia_km": (0.5, 25.0),
    "ascenso_m": (0.0, 600.0),
    "lluvia_mm_h": (0.0, 12.0),
    "paradas": (0, 18),
}
VARIABLES = tuple(LIMITES)


@dataclass(frozen=True)
class Ridge:
    intercepto: float
    medias: tuple[float, ...]
    escalas: tuple[float, ...]
    coeficientes: tuple[float, ...]
    sha256: str

    @classmethod
    def cargar(cls, ruta: Path) -> "Ridge":
        content = ruta.read_bytes()
        m = json.loads(content)
        if m["formato"] != 1 or m["algoritmo"] != "ridge" or tuple(m["variables"]) != VARIABLES:
            raise ValueError("Formato o variables del modelo incompatibles")
        medias, escalas, coef = (tuple(m[k]) for k in ("medias", "escalas", "coeficientes"))
        parametros = (*medias, *escalas, *coef, m["intercepto"])
        if not all(len(x) == len(VARIABLES) for x in (medias, escalas, coef)):
            raise ValueError("Dimensiones incompatibles en el modelo")
        if not all(math.isfinite(x) for x in parametros) or not all(x > 0 for x in escalas):
            raise ValueError("Parámetros del modelo inválidos")
        return cls(m["intercepto"], medias, escalas, coef, hashlib.sha256(content).hexdigest())

    def predecir(self, valores: dict[str, float]) -> float:
        return self.intercepto + math.fsum(
            ((valores[key] - media) / escala) * coef
            for key, media, escala, coef in zip(VARIABLES, self.medias, self.escalas, self.coeficientes, strict=True)
        )
