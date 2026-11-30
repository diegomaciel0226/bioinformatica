"""API FastAPI de regresión para recorridos sintéticos."""
import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Request
from pydantic import BaseModel, ConfigDict, Field

from modelo import LIMITES, Ridge

BASE = Path(__file__).resolve().parent
EJEMPLO = json.loads((BASE / "ejemplos/solicitud.json").read_text(encoding="utf-8"))


class Viaje(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, json_schema_extra={"examples": [EJEMPLO]})
    distancia_km: float = Field(ge=LIMITES["distancia_km"][0], le=LIMITES["distancia_km"][1], strict=True)
    ascenso_m: float = Field(ge=LIMITES["ascenso_m"][0], le=LIMITES["ascenso_m"][1], strict=True)
    lluvia_mm_h: float = Field(ge=LIMITES["lluvia_mm_h"][0], le=LIMITES["lluvia_mm_h"][1], strict=True)
    paradas: int = Field(ge=LIMITES["paradas"][0], le=LIMITES["paradas"][1], strict=True)


class Prediccion(BaseModel):
    duracion_minutos: float
    tipo_modelo: Literal["ridge"]
    origen_datos: Literal["sintetico"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.regresion = Ridge.cargar(BASE / "modelo/modelo.json")
    yield


app = FastAPI(
    title="Duración de recorridos en bicicleta",
    description="API didáctica de regresión Ridge entrenada con recorridos ficticios.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", summary="Información de la API")
def inicio():
    return {"proyecto": app.title, "documentacion": "/docs", "prediccion": "POST /predict"}


@app.get("/health", summary="Identificar el modelo cargado")
def salud(request: Request):
    return {"estado": "ok", "sha256_modelo": request.app.state.regresion.sha256}


@app.post("/predict", response_model=Prediccion, summary="Estimar minutos de recorrido")
def prediccion(viaje: Viaje, request: Request):
    minutos = request.app.state.regresion.predecir(viaje.model_dump())
    return Prediccion(duracion_minutos=round(minutos, 2), tipo_modelo="ridge", origen_datos="sintetico")
