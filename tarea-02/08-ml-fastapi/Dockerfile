ARG PYTHON_BASE=python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

FROM ${PYTHON_BASE} AS entrenamiento
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
WORKDIR /app
COPY requirements-entrenamiento.txt .
RUN python -m pip install --no-cache-dir --only-binary=:all: -r requirements-entrenamiento.txt
COPY train.py modelo.py generar_datos.py ./
COPY data/viajes_sinteticos.csv data/
ENTRYPOINT ["python", "train.py"]

FROM ${PYTHON_BASE} AS api
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir --only-binary=:all: -r requirements.txt
COPY main.py modelo.py ./
COPY modelo/modelo.json modelo/
COPY ejemplos/solicitud.json ejemplos/
USER 10001:10001
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
