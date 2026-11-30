"""Verifica la API en ejecución y guarda las respuestas si se indica una carpeta."""
import argparse
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from modelo import Ridge

BASE = Path(__file__).resolve().parent


def comprobar(url, evidencias):
    artefacto = Ridge.cargar(BASE / "modelo/modelo.json")
    ejemplo = json.loads((BASE / "ejemplos/solicitud.json").read_text(encoding="utf-8"))

    def consulta(ruta, carga=None):
        headers = {"Content-Type": "application/json"} if carga is not None else {}
        body = json.dumps(carga).encode() if carga is not None else None
        req = Request(url + ruta, data=body, headers=headers)
        try:
            with urlopen(req, timeout=10) as respuesta:
                status, raw = respuesta.status, respuesta.read()
        except HTTPError as error:
            status, raw = error.code, error.read()
        print(f"{req.get_method()} {req.full_url} -> HTTP {status}")
        return status, raw

    estado, cuerpo = consulta("/")
    assert estado == 200 and json.loads(cuerpo)["documentacion"] == "/docs"
    estado, salud = consulta("/health")
    assert estado == 200 and json.loads(salud) == {"estado": "ok", "sha256_modelo": artefacto.sha256}
    estado, docs = consulta("/docs")
    assert estado == 200 and b"SwaggerUIBundle" in docs
    estado, esquema = consulta("/openapi.json")
    assert estado == 200 and "post" in json.loads(esquema)["paths"]["/predict"]
    estado, prediccion = consulta("/predict", ejemplo)
    assert estado == 200
    esperado = round(artefacto.predecir(ejemplo), 2)
    assert json.loads(prediccion) == {
        "duracion_minutos": esperado, "tipo_modelo": "ridge", "origen_datos": "sintetico"
    }
    print(f"Solicitud: {json.dumps(ejemplo, ensure_ascii=False)}")
    print(f"Respuesta: {prediccion.decode()}")
    errores = {}
    for nombre, carga in (
        ("campo_faltante", {k: v for k, v in ejemplo.items() if k != "ascenso_m"}),
        ("distancia_fuera_del_rango", ejemplo | {"distancia_km": 26}),
        ("paradas_no_entero", ejemplo | {"paradas": 2.5}),
        ("campo_no_permitido", ejemplo | {"variable_extra": 1}),
    ):
        estado, cuerpo = consulta("/predict", carga)
        assert estado == 422 and json.loads(cuerpo)["detail"]
        errores[nombre] = {"solicitud": carga, "http": estado, "respuesta": json.loads(cuerpo)}
        print(f"Validación {nombre}: rechazo esperado")

    if evidencias:
        evidencias.mkdir(parents=True, exist_ok=True)
        for nombre, contenido in (("salud.json", salud), ("docs.html", docs), ("openapi.json", esquema),
                                   ("respuesta.json", prediccion),
                                   ("solicitudes_invalidas.json", json.dumps(errores, indent=2).encode())):
            (evidencias / nombre).write_bytes(contenido + b"\n")
        (evidencias / "solicitud.json").write_bytes((BASE / "ejemplos/solicitud.json").read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://127.0.0.1:18000")
    parser.add_argument("--evidencias", type=Path)
    args = parser.parse_args()
    comprobar(args.base.rstrip("/"), args.evidencias)
