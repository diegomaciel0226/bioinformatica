# Validación · Tarea 04

Fuente docente: `Tarea4_SLURM_Docker_FASTQ_completa.pdf`. La copia de `giovtorres/slurm-docker-cluster` se fijó al commit `9001503b42e7277c7ff45c08aeecdb6427474d68`. Se usaron imágenes precompiladas por digest en lugar de construirlas con `make build`. Los manifiestos sumaron 737,436,120 bytes comprimidos para linux/amd64. El proyecto Compose se llamó `bioinfo04` y ejecutó controlador, contabilidad, MariaDB y dos workers. [Repositorio de origen](https://github.com/giovtorres/slurm-docker-cluster/tree/9001503b42e7277c7ff45c08aeecdb6427474d68)

## Reproducir desde la raíz

Instala las herramientas de `tarea-04/environment.yml` en un entorno aislado. Si se concentran todas en un solo prefijo, define `BIOINFO04_BASE` y `BIOINFO04_TOOLS` con esa misma ruta absoluta. El clúster monta los prefijos en modo lectura. Para ejecutar localmente carga las herramientas en PATH.

```bash
bash scripts/registrar_ejecucion.sh .evidencias/tarea-04/local.log bash tarea-04/run.sh local
git clone --no-checkout https://github.com/giovtorres/slurm-docker-cluster.git .evidencias/tarea-04/slurm-docker-cluster
git -C .evidencias/tarea-04/slurm-docker-cluster checkout --detach 9001503b42e7277c7ff45c08aeecdb6427474d68
bash scripts/registrar_ejecucion.sh .evidencias/tarea-04/slurm.log bash tarea-04/run.sh slurm
```

Ejecuta los dos comandos de Git sólo si aún falta la copia fijada. El Compose usa Docker Desktop, un proyecto propio y servicios sin puertos publicados. El archivo privado `docker.env` se genera dentro de evidencias. Las imágenes se verificaron por digest para AMD64. La etiqueta inicial 26.05.5-2.1.0 anunciada no existía en el registro, por lo que se usó el manifiesto comprobado de 26.05.5.

## Resultados

- Corrida local y corrida SLURM con código cero. SLURM ejecutó trabajos batch, bucle, Array de seis tareas y MultiQC con afterok. La cola y sacct constan en `slurm.log` y `clúster-verificado.log`.
- SeqKit, FastQC y Trimmomatic procesaron seis muestras de 25,000 pares. MultiQC integró 24 informes. `proyecto-slurm/resultados/comparacion.tsv` controla conteos, longitudes y calidad.
- El Array se asignó por completo a c1 y el scheduler anunció ocho CPU y 7,833 MB por nodo. Docker limitó cada worker a dos CPU y 2,560 MiB. El experimento mide la ejecución observada con esos recursos.
- Tras guardar evidencias se detuvieron sólo los cinco contenedores del ejercicio. `detencion.log` registra el comando. Se conservaron sus volúmenes.
- Entrega: `.evidencias/tarea-04/entrega/`, con PDF de 18 respuestas y ZIP del proyecto validado.
