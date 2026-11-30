# Duración de recorridos en bicicleta · Ridge y FastAPI

Proyecto individual de la Tarea 02. Estima la duración en minutos a partir de distancia, ascenso, intensidad de lluvia y número de paradas. Los datos representan recorridos ficticios y las métricas corresponden a esa simulación. El problema, el dataset y el algoritmo son distintos del ejemplo de clasificación de vinos con Random Forest.

## Datos y modelo

[El CSV](data/viajes_sinteticos.csv) conserva 800 filas generadas con semilla `2026112802`. La duración combina los cuatro predictores, un término proporcional a la raíz cuadrada de la distancia y ruido normal de desviación estándar 3,2 minutos. [El generador](generar_datos.py) contiene la fórmula y las distribuciones completas.

[El entrenamiento](train.py) separa 640 recorridos para ajustar y 160 para evaluar con semilla 9179. Ridge usa una penalización L2 con α=1 y deja el intercepto libre. El promedio y la desviación de cada variable se estiman en entrenamiento. Esto evita que los metros de ascenso y el número de paradas queden penalizados de manera distinta solo por la escala. El ajuste usa NumPy. [El modelo JSON](modelo/modelo.json) conserva el orden de variables, escalado, intercepto, coeficientes y huella del CSV. FastAPI carga ese JSON al iniciar y aplica la fórmula en Python. [Métricas de prueba y comparador](modelo/metricas.json)

## Regenerar datos y entrenar en Docker

Desde esta carpeta, con Docker Desktop disponible en WSL:

```bash
comprobacion=$(mktemp -d)
python3 -B generar_datos.py --salida "$comprobacion/viajes_sinteticos.csv"
cmp data/viajes_sinteticos.csv "$comprobacion/viajes_sinteticos.csv"

docker build --progress=plain --target entrenamiento -t bici-entrenamiento:local .
ajuste="$comprobacion/modelo"
mkdir -p "$ajuste"
docker run --rm --user "$(id -u):$(id -g)" \
  --mount "type=bind,source=$ajuste,destination=/salida" \
  bici-entrenamiento:local --salida /salida
cmp modelo/modelo.json "$ajuste/modelo.json"
cmp modelo/metricas.json "$ajuste/metricas.json"
```

Las comparaciones byte a byte se verificaron en Linux x86_64 con la imagen base y las versiones fijadas. El Dockerfile usa el digest de Python 3.12 Slim empleado en la validación. La imagen de entrenamiento instala NumPy. La imagen de servicio instala únicamente las dependencias de la API e incorpora el modelo guardado. El proceso de la API se ejecuta con UID 10001.

## Construir y comprobar la API

```bash
docker build --progress=plain --target api -t bici-api:local .
docker image ls bici-api
PUERTO_HOST=18001
docker run -d --name bici-api-replica -p "127.0.0.1:$PUERTO_HOST:8000" bici-api:local
docker ps --filter name=bici-api-replica
docker port bici-api-replica 8000/tcp
curl --fail --retry 5 --retry-all-errors --retry-delay 1 "http://127.0.0.1:$PUERTO_HOST/health"
printf '\n'
python3 -B verificar_api.py --base "http://127.0.0.1:$PUERTO_HOST"
curl --fail --header 'Content-Type: application/json' \
  --data-binary @ejemplos/solicitud.json "http://127.0.0.1:$PUERTO_HOST/predict"
docker logs --tail 40 bici-api-replica
```

En la ejecución archivada, el puerto del host fue 18000. El ejemplo usa 18001 para coexistir con ella. En el navegador, abre `/docs` en el puerto publicado y ejecuta el ejemplo de `POST /predict`. Con los datos y modelo incluidos, la solicitud de ejemplo produjo 38,2 minutos. `GET /health` devuelve la huella SHA-256 del modelo cargado. El comprobador valida también OpenAPI y cuatro rechazos HTTP 422.

Swagger usa los recursos públicos configurados por FastAPI. Las rutas de predicción y OpenAPI funcionan localmente una vez construida la imagen. [Documentación interactiva de FastAPI](https://fastapi.tiangolo.com/tutorial/first-steps/#interactive-api-docs)
