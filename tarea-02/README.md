# Tarea 02 · Portafolio Docker

Este portafolio reúne siete prácticas de Docker y el proyecto individual de Machine Learning con FastAPI. Se validó con Docker Desktop y Docker Compose en Ubuntu sobre WSL 2 (Linux x86_64). El terminal debe poder ejecutar `docker version` y `docker compose version`. La primera construcción puede requerir acceso a registros de imágenes y repositorios de dependencias.

| Proyecto | Comprobación principal |
|---|---|
| [01 · Instalación](01-instalacion/) | Hello World y página en Nginx |
| [02 · Python y Pandas](02-python-pandas/) | Estadística de seis filas y exportación de imagen |
| [03 · Flask y MySQL](03-flask-mysql/) | Docker Compose, red, puertos y volumen persistente |
| [04 · R y Python](04-multietapa/) | Generación y consumo del CSV en dos etapas |
| [05 · CMD y ENTRYPOINT](05-cmd-entrypoint/) | Comando predeterminado, reemplazo y argumentos |
| [06 · TensorFlow](06-tensorflow/) | MobileNetV2 y montaje de fotos de prueba |
| [07 · Optimización](07-optimizacion/) | Tres recetas con el mismo resultado y distinto tamaño |
| [08 · Ridge y FastAPI](08-ml-fastapi/README.md) | Entrenamiento reproducible, API y predicción |

Los contenedores de ejecución breve terminan al completar el programa. Consulta su estado con `docker ps -a`. Los servicios web se publican en la interfaz local para la práctica.

Los ejemplos de comandos parten de cada carpeta indicada. Usa nombres distintos y un puerto libre si los ejemplos coinciden con recursos activos.

## 01 · Instalación y sitio de comprobación

Desde `01-instalacion/`:

```bash
docker version
docker compose version
docker run --name clase02-hello hello-world:latest
docker build -f dockerfile -t clase02-nginx:local .
docker run -d --name clase02-nginx -p 127.0.0.1:18089:80 clase02-nginx:local
docker ps --filter name=clase02-nginx
curl -fsS --retry 5 --retry-all-errors --retry-delay 1 http://127.0.0.1:18089/ | cmp - sitio/index.html
```

## 02 · Python y Pandas

Desde `02-python-pandas/`:

```bash
docker build -t clase02-pandas:local .
docker run --name clase02-pandas clase02-pandas:local
docker ps -a --filter name=clase02-pandas
docker save -o /tmp/clase02-pandas.tar clase02-pandas:local
docker load -i /tmp/clase02-pandas.tar
```

El CSV y el programa corresponden a los archivos locales de la práctica. El TAR exportado es una copia local de la imagen. La salida incluye seis registros y el contenedor termina con código 0.

## 03 · Flask, MySQL y Compose

Consulta el [README de Flask](03-flask-mysql/README.md) para generar credenciales locales y montar el volumen de pruebas.

## 04 · Multietapa R y Python

Desde `04-multietapa/`:

```bash
docker build --progress=plain -t clase02-r-python:local .
docker run --name clase02-r-python clase02-r-python:local
docker run --name clase02-r-csv clase02-r-python:local cat /app/resultado.csv
docker run --name clase02-r-check clase02-r-python:local sh -c 'if command -v R; then exit 1; else echo "R ausente"; fi'
```

La primera etapa genera el CSV con R. La segunda conserva el CSV y el programa de Python.

## 05 · CMD frente a ENTRYPOINT

Desde `05-cmd-entrypoint/`:

```bash
docker build -f Dockerfile.cmd -t clase02-cmd:local .
docker build -f Dockerfile.entrypoint -t clase02-entrypoint:local .
docker run --name clase02-cmd-base clase02-cmd:local
docker run --name clase02-entry-base clase02-entrypoint:local
docker run --name clase02-entry-args clase02-entrypoint:local hola mundo
docker run --name clase02-cmd-completo clase02-cmd:local python programa.py hola mundo
```

Esta ejecución intenta reemplazar CMD por `hola` y se espera que termine con error:

```bash
docker run --name clase02-cmd-error clase02-cmd:local hola mundo
```

## 06 · TensorFlow

Desde `06-tensorflow/`:

```bash
docker build --progress=plain -t clase02-tensorflow:local .
docker run --name clase02-tf-a --mount "type=bind,source=$PWD/imagenes,destination=/app/imagenes,readonly" clase02-tensorflow:local imagenes/labrador_referencia.jpg
docker run --name clase02-tf-b --mount "type=bind,source=$PWD/imagenes,destination=/app/imagenes,readonly" clase02-tensorflow:local imagenes/labrador_alternativo.jpg
```

La primera ejecución de un contenedor nuevo puede descargar pesos y clases de ImageNet. Se incluyen dos fotografías alternativas de dominio público con [procedencia y huellas](06-tensorflow/imagenes/FUENTES.md).

## 07 · Comparación de tamaños

Desde `07-optimizacion/`:

```bash
docker build -f Dockerfile.normal -t clase02-opt-normal:local .
docker build -f Dockerfile.alpine -t clase02-opt-alpine:local .
docker build -t clase02-opt-multietapa:local .
docker run --name clase02-opt-normal clase02-opt-normal:local
docker run --name clase02-opt-alpine clase02-opt-alpine:local
docker run --name clase02-opt-multietapa clase02-opt-multietapa:local
docker image inspect clase02-opt-normal:local clase02-opt-alpine:local clase02-opt-multietapa:local --format '{{index .RepoTags 0}} {{.Size}}'
```

Las tres variantes comparten los mismos datos, código y versiones de dependencias. Los tres contenedores deben procesar cinco filas y calcular un promedio de 29,6.

## 08 · Ridge y FastAPI

Sigue el [README del proyecto individual](08-ml-fastapi/README.md) para regenerar el CSV sintético, entrenar y verificar las huellas del modelo y las métricas. La imagen de servicio publica FastAPI con Swagger en `/docs`, y la solicitud de ejemplo a `POST /predict` devuelve 38,2 minutos.
