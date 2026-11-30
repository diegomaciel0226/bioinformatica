FROM r-base:latest AS build
WORKDIR /app
COPY generar.R .
RUN Rscript generar.R

FROM python:3.12-slim
WORKDIR /app
COPY analizar.py .
COPY --from=build /app/resultado.csv .
CMD ["python", "analizar.py"]
