# Validación · Tarea 10

Fuente docente: `Practica_10_Snakemake_genomica.txt`, versión extensa, checklist de 14 puntos y ajuste 21.1. Con `bioinfo` y Snakemake 9.22.0, Graphviz y Conda en PATH:

```bash
bash scripts/registrar_ejecucion.sh .evidencias/tarea-10/pipeline.log bash tarea-10/run.sh
bash scripts/registrar_ejecucion.sh .evidencias/tarea-10/experimentos.log bash tarea-10/experimentos.sh
bash tarea-10/run.sh .evidencias/tarea-10/proyecto-conda --software-deployment-method conda
```

Las dos primeras ejecuciones usan una copia de evidencias. Los ensayos apartan sólo archivos generados y restauran los bytes del FASTQ inicial antes de incorporar la cuarta muestra. Los YAML de `envs/` pinnean los cuatro entornos de reglas. El perfil SLURM es conceptual.

## Checklist

1. Snakefile completo con referencia indexada y 30 trabajos para tres muestras.
2. Configuración principal y superposición de cuatro muestras.
3. Generador de datos y script de gráficas.
4. FASTA de 10 kb y FASTQ sintéticos.
5. Informes HTML FastQC y capturas de navegador.
6. BAM, BAI, VCF, CSI, flagstat, cobertura y MAPQ.
7. Gráficas genómicas para cuatro muestras.
8. DAG, grafo de reglas y de archivos.
9. Seis resultados del ejercicio de wildcards con conteo 3.
10. Ensayos de incrementalidad, entrada editada, cambio de código y forzado.
11. Comparación de 1/2/4 núcleos y límites de memoria.
12. Cuatro entornos Conda creados y usados.
13. Regla `mapping_quality` con validación de reconstrucción y cuarta muestra.
14. PDF con resultados y ZIP verificable en `.evidencias/tarea-10/entrega/`.

Incidencias y evidencias en `.evidencias/tarea-10/`: caché de Snakemake no escribible en el primer intento, escapado AWK corregido, primera corrida Conda con FastQC 0.12.1 y nueva corrida Conda con 0.13.0. Los logs `pipeline.log`, `experimentos.log` y `conda.log` son las corridas finales. `experimentos/tiempos.tsv` conserva los tiempos y `capturas/` los PNG obtenidos con Chromium.

Para usar la copia extraída del ZIP, entra a `snakemake_genomica` y ejecuta `snakemake --cores 4`. Puedes probar los cuatro FASTQ con `snakemake --cores 4 --configfile config.cuatro.yaml`. Para medir desde un estado limpio, prepara un directorio con `bash run.sh RUTA_NUEVA` y usa esa misma ruta al ejecutar `bash experimentos.sh RUTA_NUEVA`.
