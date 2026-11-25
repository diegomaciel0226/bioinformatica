# Validación · Tarea 05

Fuente docente: `Tarea5_FASTQ_SAM_BAM_Gustavo.docx.pdf`. Se reprodujo el diseño base de 5 Mb, 3× y ART HiSeq 2500. La extensión de contaminación sugerida al final del PDF no forma parte de esta corrida.

Desde la raíz, con ART, BWA, SAMtools y FastQC en PATH:

```bash
bash scripts/registrar_ejecucion.sh .evidencias/tarea-05/ejecucion.log bash tarea-05/run.sh
```

La primera ejecución falló por la opción `-o` en FastQC 0.13.0. El pipeline corregido usó `--outdir` y terminó con código cero. Se verificaron los dos BAM con quickcheck, sus índices y la consulta regional. Original y filtrado conservaron 100,000 lecturas y 2.999995× de profundidad media, incluyendo ceros. El verificador comprobó los cinco millones de posiciones por BAM.

`.evidencias/tarea-05/proyecto/` conserva FASTQ, informes FastQC, SAM, BAM, cobertura y métricas. `.evidencias/tarea-05/entrega/` conserva el PDF de las 15 preguntas y el proyecto empaquetado. El detalle de la corrida está en `ejecucion.log` e `intento-opcion-fastqc.log`.
