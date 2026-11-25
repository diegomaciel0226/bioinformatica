# Estado de las prácticas 03 a 10

**24 de noviembre de 2026 · WSL2 Ubuntu · rama `feature/bioinformatica-tareas-03-10`**

Se leyeron los enunciados originales, los tres chats completos, el prompt maestro, la auditoría y la guía. El inventario incluye la extracción con `pdftotext -layout`, el OCR de las 20 páginas de VEP y los hashes de los PDF. [Inventario de lectura](../.evidencias/lectura/inventario.log)

Los programas y su documentación están en `tarea-03/` a `tarea-10/`. Las ejecuciones, datos, capturas y entregables originales se conservaron en `.evidencias/`, disponible en la máquina de trabajo. El índice de entregables distingue las copias completas de los ZIP ligeros e indica la ubicación original de cada archivo. [Entregables versionados](../entregables/README.md)

## Cierre tras la auditoría externa

Se revisaron el informe externo y el prompt de cierre. Se cotejaron los SHA-256 de cinco ZIP y seis PDF originales contra el manifiesto de auditoría. Se verificaron los CRC de los ZIP y se abrieron los PDF con `pypdf`, incluida la comprobación de que sus copias dentro de los ZIP son idénticas. Se conservaron los entregables y los resultados previos, sin volver a ejecutar los pipelines de la 04, 05, 06, 07 y 10. Para el aula usa los archivos originales enlazados abajo desde `.evidencias/tarea-XX/entrega/`. [Informe externo](../.codex-materiales/INFORME_AUDITORIA_BIOINFORMATICA_03_10.md) · [Verificación de originales](../.evidencias/cierre-03-10.iyyLAz/revision-originales.log)

## Entregas y acciones pendientes

| Práctica | Estado | Evidencia y resultado | Qué debes hacer para entregar |
|---|---|---|---|
| 03 · Shell | **ENTREGA_LISTA** | Se validó el archivo guardado más reciente de Colab. Contiene las 26 celdas de código ejecutadas, todas con salidas y sin errores del kernel. [Notebook ejecutado](../tarea-03/Tarea_03_Shell_Colab.ipynb) | Entregar el `.ipynb` ejecutado y compartir el enlace de la sesión de Colab si lo solicita el aula. [Pasos](../tarea-03/VALIDACION.md) |
| 04 · SLURM | **ENTREGA_LISTA** | Seis tareas del Array completadas. MultiQC integró 24 reportes después de `afterok`. [ZIP](../.evidencias/tarea-04/entrega/entrega_tarea04.zip) · [PDF con 18 respuestas](../.evidencias/tarea-04/entrega/practica_04.pdf) | Entregar el PDF y el proyecto empaquetado. |
| 05 · FASTQ, SAM y BAM | **ENTREGA_LISTA** | 100,000 lecturas primarias mapeadas. El filtro conservó todos los registros y la profundidad media fue 2.999995×. [ZIP](../.evidencias/tarea-05/entrega/entrega_tarea05.zip) · [PDF con 15 respuestas](../.evidencias/tarea-05/entrega/practica_05.pdf) | Entregar el PDF y el ZIP con los archivos y las métricas. |
| 06 · BCFtools y BEDTools | **ENTREGA_LISTA** | 286 TP, 0 FP y 4 FN frente a 290 alelos sintéticos. Recall 0.986207 y F1 0.993056. [ZIP](../.evidencias/tarea-06/entrega/entrega_tarea06.zip) · [PDF con 47 respuestas](../.evidencias/tarea-06/entrega/practica_06.pdf) | Entregar el ZIP y el PDF. |
| 07 · Variantes reales de chr20 | **ENTREGA_LISTA** | 786,893 alelos normalizados, 619,453 con AF <1 % y 5,000 anotados por SnpEff y VEP. Cinco fichas con AF y CADD de gnomAD, una con REVEL. [ZIP](../.evidencias/tarea-07/entrega/entrega_chr20.zip) · [Interpretación](../.evidencias/tarea-07/entrega/interpretacion.pdf) · [Diagnóstico VQSR](../.evidencias/tarea-07/entrega/diagnostico_vqsr.pdf) | Entregar `entrega_chr20.zip`, que ya contiene ambos PDF. |
| 08 · E-utilities y TP53 | **ENTREGA_LISTA** | Corrida real de TP53 humano, Gene ID 7157. Se verificaron 25 mRNA, 1,436 proteínas recuperadas, 25 proteínas RefSeq y 625 filas didácticas coincidentes en CSV y TSV. [ZIP definitivo](../.evidencias/tarea-08/entrega/entrega_tp53.zip) | Entregar el ZIP. Incluye el script, los cuatro archivos del enunciado y las evidencias de ejecución y validación. |
| 09 · Bash, Biopython y BLAST | **PRÁCTICA_ORIGINAL_PENDIENTE** | El experimento vegetal sigue disponible por separado. El flujo original de selección de genomas completos de coronavirus y mapeo de regiones relacionadas con adaptación a hospedadores quedó fuera del cierre. [Estado y alcance](../tarea-09/VALIDACION.md) | Solicitar al docente una alternativa aprobada si se quiere usar el experimento vegetal. |
| 10 · Snakemake | **ENTREGA_LISTA** | Cuatro variantes esperadas detectadas en cuatro muestras. Pruebas incrementales, paralelismo, MAPQ, Conda y capturas FastQC aprobadas. [ZIP](../.evidencias/tarea-10/entrega/snakemake_genomica.zip) · [PDF](../.evidencias/tarea-10/entrega/reporte_snakemake.pdf) | Entregar el ZIP y el PDF. |

## Comandos e incidencias por práctica

Los logs con prefijo de fecha registran el comando completo, stdout/stderr y código de retorno. Los pasos de los pipelines se pueden consultar en sus trazas Bash y Snakemake. Ejecuta los comandos desde la raíz con el entorno de la práctica en PATH.

### 03 · Shell

- Se preparó el notebook para Google Colab con un bloque que acepta el CSV cargado en `/content` o lo descarga de Kaggle y comprueba su huella. Se ejecutaron las 26 celdas localmente mediante `tarea-03/scripts/ejecutar_notebook.py` con ambos modos. Una descarga fallida simulada dejó intacta la ruta del CSV y mostró el paso manual. [Carga manual](../.evidencias/tarea-03/cierre.BwhGPg/jupyter-manual.log) · [Descarga oficial](../.evidencias/tarea-03/cierre.BwhGPg/jupyter-automatico.log) · [Fallo controlado](../.evidencias/tarea-03/cierre.BwhGPg/descarga-fallida.log)
- Se generó el notebook con `python3 tarea-03/scripts/crear_notebook.py` y se ejecutó con `python tarea-03/scripts/ejecutar_notebook.py tarea-03/Tarea_03_Shell.ipynb .evidencias/tarea-03 .evidencias/tarea-03/Tarea_03_Shell_ejecutada.ipynb`. Se verificó el esquema .ipynb y el contenido del reporte.
- Se descargó el ZIP público de Kaggle, se verificó el SHA-256 y se obtuvo `Unknown` para la licencia en los metadatos oficiales. El primer intento con `python -m nbclient` falló porque ese paquete carece de CLI por `__main__`. El sandbox bloqueó el socket local del kernel en el segundo intento. La API de nbclient completó la ejecución con acceso al socket local.
- Se observaron los retornos esperados 1 sin argumento y 2 para archivo inexistente. Para la integración se validó el esquema con `nbformat.validate` y se comprobó que la copia más reciente de Colab conserva las 26 celdas de código con resultados, incluido el reporte de 1,000 estudiantes. [Validación](../tarea-03/VALIDACION.md) · [Ejecución](../.evidencias/tarea-03/ejecucion.log) · [Reporte](../.evidencias/tarea-03/proyecto_shell/resultados/reporte.txt)

### 04 · SLURM y Docker

- `bash tarea-04/run.sh local` y `bash tarea-04/run.sh slurm` completaron. Se clonó el clúster en evidencias y se fijó el commit `9001503b42e7277c7ff45c08aeecdb6427474d68`. La etiqueta exacta anunciada devolvió 404. Se usó la versión precompilada 26.05.5 por digest, con 737 MB de capas comprimidas incluyendo MariaDB. El Compose aislado no publicó puertos.
- `srun`, `sbatch`, `squeue`, `sacct` y la dependencia `afterok` produjeron evidencia real. SLURM anunció c1 y c2. El Array corrió en c1 con un máximo de dos tareas activas. Docker limitó cada worker a dos CPU y 2,560 MiB. Los dos nodos estuvieron disponibles, aunque la asignación de esta corrida quedó en uno.
- Sólo se detuvieron los cinco contenedores de este ejercicio después de recopilar el historial. [Validación](../tarea-04/VALIDACION.md) · [Ejecución SLURM](../.evidencias/tarea-04/slurm.log) · [Contabilidad](../.evidencias/tarea-04/clúster-verificado.log) · [Detención](../.evidencias/tarea-04/detencion.log)

### 05 · FASTQ, SAM y BAM

- `bash tarea-05/run.sh` ejecutó ART, FastQC, BWA y SAMtools. FastQC 0.13.0 rechazó `-o` en la primera corrida. Se corrigió a `--outdir` y se completó el análisis, con `samtools quickcheck` para ambos BAM y comprobación de 5 Mb de depth por BAM.
- El diseño se ajustó al ejercicio base del docente. La contaminación experimental sugerida al final se dejó como extensión. [Validación](../tarea-05/VALIDACION.md) · [Ejecución](../.evidencias/tarea-05/ejecucion.log) · [Primer intento](../.evidencias/tarea-05/intento-opcion-fastqc.log) · [Métricas](../.evidencias/tarea-05/proyecto/resultados/comparacion.tsv)

### 06 · Llamado de variantes

- `bash tarea-06/run.sh` generó la referencia, los haplotipos y la verdad sintética porque el generador del enunciado estaba truncado. Se ejecutaron ART, BWA, BCFtools y BEDTools. La llamada por tubería dio los mismos registros que el BCF intermedio y `concat` reprodujo los registros normalizados. `merge` se explicó para una cohorte de varias muestras, como indica el enunciado de una sola muestra.
- Se verificaron la coincidencia estricta de alelos, las regiones BED, la cobertura y la fracción alélica. Los cuatro FN cayeron en repeticiones. Los cálculos de TP, FP y FN evalúan el alelo, sin exigir genotipo idéntico. [Validación](../tarea-06/VALIDACION.md) · [Ejecución](../.evidencias/tarea-06/ejecucion.log) · [Métricas](../.evidencias/tarea-06/proyecto/comparacion/metricas.tsv)

### 07 · chr20 real

- En el ZIP original se confirmaron el CSV de interpretación con 5,000 claves alélicas distintas, el TSV íntegro de frecuencias con 786,893 registros, los dos PDF, los scripts y las gráficas. La anotación con GFF3 local omitió algunas clases de características y tiene cobertura distinta a la caché completa de VEP. El PDF de VQSR documenta un diagnóstico. El modelo no se entrenó. [Verificación del original](../.evidencias/cierre-03-10.iyyLAz/revision-originales.log)
- `bash tarea-07/run.sh` recortó 787,860 registros con 3,202 muestras y verificó la conversión VCF/BCF. La descarga secuencial superó su tiempo de espera. Se recuperó por rangos, se reemplazó un bloque con CRC inválido usando bytes de la misma fuente y se validó todo el VCF con `bgzip -@ 4 -t`. Los hashes de posiciones, alelos, INFO y genotipos del intervalo reprocesado coincidieron con el intervalo analizado.
- `bash tarea-07/analizar_normalizado.sh` recuperó el análisis tras el PASS literal vacío. Los 786,893 SNP e INDEL carecían de FILTER asignado y QUAL y se usaron como subconjunto explícito para frecuencias. Salieron 4,596 coincidencias exactas con ClinVar en todo el intervalo y 4 en los candidatos anotados.
- `bash tarea-07/anotar.sh` ejecutó SnpEff y VEP. La primera ejecución de VEP con la opción explícita `--offline` solicitó una caché inexistente. La ejecución corregida cargó sólo GFF3 indexado, en modo local, y anotó 5,000 alelos. Se eligió esta vía al comprobar que la caché completa requería 25.3 GB. VEP informó tipos de GFF3 que omitió. No se entrenó VQSR, conforme al diagnóstico.
- `python tarea-07/scripts/consultar_predicciones.py .evidencias/tarea-07/proyecto/anotaciones` y `integrar_anotaciones.py` verificaron cinco consultas de gnomAD y el campo `revel_max`. Las pruebas de fixtures discriminaron ALT diferentes en la misma posición. [Validación](../tarea-07/VALIDACION.md) · [Reparación del VCF](../.evidencias/tarea-07/reparacion-bgzf.log) · [Comparación del intervalo](../.evidencias/tarea-07/comparacion-fuente-reparada.log) · [Anotación](../.evidencias/tarea-07/anotacion.log)

### 08 · TP53

- El usuario ejecutó `bash tarea-08/ejecutar_en_vivo.sh` en su terminal WSL. Los logs de la consulta real a NCBI y de su validación registraron `exit_code=0`. Los datos originales están en `.evidencias/tarea-08/ejecucion-viva.tcWNXY/ncbi_results/`. [Ejecución](../.evidencias/tarea-08/ejecucion-viva.tcWNXY/ejecucion.log) · [Validación original](../.evidencias/tarea-08/ejecucion-viva.tcWNXY/validacion.log)
- Se revisaron los archivos con `python tarea-08/validar_resultados.py .evidencias/tarea-08/ejecucion-viva.tcWNXY/ncbi_results`, sin consultas adicionales a NCBI. Ambos XML confirmaron TP53 humano y resultaron idénticos byte a byte. El FASTA principal conserva los 1,436 registros proteicos recuperados. El FASTA complementario contiene los 25 RefSeq usados en las tablas. Las 625 filas son el producto cartesiano didáctico de 25 mRNA y 25 accesiones proteicas RefSeq. [Revisión local](../.evidencias/tarea-08/entrega/revision_local.log)
- `unzip -tq .evidencias/tarea-08/entrega/entrega_tp53.zip` confirmó la integridad del paquete. Contiene el script, los cuatro archivos requeridos, el FASTA RefSeq complementario y las evidencias. Se comprobó que ningún miembro contenga una dirección de correo. Los XML completos permanecen en el directorio original, con sus SHA-256 dentro del ZIP. [Empaquetado](../.evidencias/tarea-08/entrega/empaquetado.log) · [Validación](../tarea-08/VALIDACION.md)
- El primer intento del agente quedó pendiente porque `NCBI_EMAIL` no estaba disponible en su entorno. Esa incidencia se resolvió al lanzar la consulta desde la terminal del usuario. [Pruebas iniciales](../.evidencias/tarea-08/cierre.jKhBnR/pruebas-fixtures.log)

### 09 · Coronavirus pendiente y experimento vegetal

- La auditoría confirma que los dos enunciados requieren genomas completos de coronavirus de distintos hospedadores y un análisis de adaptación a partir de regiones anotadas. Ese flujo no se implementó ni se ejecutó. No hay un ZIP de la práctica original. Los archivos del experimento vegetal se conservaron con su nombre y ubicación. [Alcance](../tarea-09/VALIDACION.md)
- `bash tarea-09/comparar_cloroplastos.sh` y `python tarea-09/comparar_cloroplastos.py` analizaron datos de ENA con BLAST local. La primera corrida Python detectó nombres diferentes entre el FASTA y EMBL. Se corrigió usando accesión versionada y coincidencia de secuencia y tamaño. Coincidieron las tres tablas finales. El par Oryza–Zea registró 96.009 % de identidad en su HSP.
- El módulo Bash de EDirect se probó con datos de estructura local y con el control de ausencia de correo. Las consultas EDirect/Biopython a NCBI quedan pendientes de `NCBI_EMAIL`. El ejercicio adaptado utilizó registros descargados directamente de ENA. [Validación](../tarea-09/VALIDACION.md) · [Descarga ENA](../.evidencias/tarea-09/descarga.log) · [Comparación](../.evidencias/tarea-09/coincidencia.log)

### 10 · Snakemake

- `bash tarea-10/run.sh`, `bash tarea-10/experimentos.sh` y `bash tarea-10/run.sh "$PWD/.evidencias/tarea-10/proyecto-conda" --software-deployment-method conda --conda-prefix "$PWD/.evidencias/tarea-10/conda"` se validaron con Snakemake 9.22.0. La prueba Conda usó la ruta absoluta de evidencias porque el script cambia al directorio del proyecto.
- Se corrigió una caché de Snakemake sin permisos, el escapado de AWK para MAPQ y un desplazamiento de calidad interpretado por FastQC 0.12.1 mediante la actualización a 0.13.0. Conda generó los cuatro entornos de reglas. La comparación de la corrida Conda con BCFtools 1.25 mostró una advertencia de tipo INFO/MQ, con extracción y conteos correctos.
- Se verificaron el BAI, las gráficas, la regeneración selectiva de MAPQ, el cambio real de FASTQ, una cuarta muestra y el ejercicio de dos wildcards. El cambio de fecha sin cambio de contenido preservó los resultados. Se midieron 8.32, 12.42 y 6.35 s para 1, 2 y 4 núcleos. Se capturaron cuatro informes FastQC en Chromium. [Checklist](../tarea-10/VALIDACION.md) · [Ejecución](../.evidencias/tarea-10/pipeline.log) · [Experimentos](../.evidencias/tarea-10/experimentos.log) · [Conda](../.evidencias/tarea-10/conda.log)

## Recursos y archivos de trabajo

El inventario inicial observó 8 CPU, 7.7 GiB de RAM y 945 GiB libres en el volumen de trabajo. Se reutilizó `bioinfo` y las herramientas adicionales se instalaron en prefijos aislados. El inventario, los intentos fallidos y los ZIP verificados se conservan en `.evidencias/`. [Recursos](../.evidencias/recursos.txt) · [Empaquetado](../.evidencias/empaquetado.log)
