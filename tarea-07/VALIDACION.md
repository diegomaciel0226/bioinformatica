# Validación · Tarea 07

Las fuentes docentes fueron `Practica_07_variantes_chr20.txt` y `VEP.pdf`. La región es chr20:16,111,042–48,333,125 de GRCh38. Se analizaron variantes reales del panel 1000 Genomes, ClinVar y las consecuencias de Ensembl 115. La selección de candidatos usó los primeros 5,000 alelos raros por posición.

## Reproducir desde la raíz

Instala las herramientas de `tarea-07/environment.yml` en un prefijo aislado o agrega al PATH las herramientas de los entornos utilizados. El Perl de Ensembl VEP debe estar en PATH junto a `vep`.

```bash
bash tarea-07/descargar.sh
bash scripts/registrar_ejecucion.sh .evidencias/tarea-07/procesamiento.log bash tarea-07/run.sh
bash scripts/registrar_ejecucion.sh .evidencias/tarea-07/anotacion.log bash tarea-07/anotar.sh
python tarea-07/scripts/consultar_predicciones.py .evidencias/tarea-07/proyecto/anotaciones
python tarea-07/scripts/integrar_anotaciones.py .evidencias/tarea-07/proyecto/anotaciones
python tarea-07/scripts/graficar_anotaciones.py .evidencias/tarea-07/proyecto/anotaciones/tabla_interpretacion.csv .evidencias/tarea-07/proyecto/resultados/consecuencias.png
PYTHONPATH=tarea-07/scripts python -m unittest discover -s tarea-07/tests -v
```

## Decisiones verificadas

- Se descargaron las fuentes humanas sin superar el límite individual de 5 GB. Los tamaños y URL están en `tamanos-remotos.log`, `fuentes.tsv` y `recursos-anotacion.log`. El FASTA y el GFF3 se limitaron a chr20. VEP utilizó GFF3 local indexado porque su caché de 25.3 GB excede el presupuesto. SnpEff construyó la base local desde los mismos modelos. Las advertencias por tipos de características excluidas quedan en `proyecto/anotaciones/chr20_vep.vcf_warnings.txt` y `proyecto/resultados/snpeff-build.log`.
- La descarga secuencial se agotó por tiempo y se recuperaron 687,320,087 bytes en rangos HTTP verificados. La auditoría BGZF encontró un bloque dañado en el offset 109,274,437. Se recuperó el bloque legítimo desde la misma URL y se verificó la fuente completa con `bgzip -@ 4 -t`. El SHA-256 final es `9e936fdf434a4aa4ff1d37c0d386a13a43a7211d4f09fb5da811ed6eb5125626`. Los hashes de posiciones, alelos, INFO y genotipos del intervalo reconstruido y el procesado fueron idénticos. Se guardaron los intentos y la verificación en `.evidencias/tarea-07/`.
- El primer análisis de AF se quedó sin registros por el filtro PASS literal. En este VCF, los 786,893 SNP/INDEL normalizados tienen FILTER y QUAL ausentes. Se conservó el conjunto PASS vacío y se repitieron frecuencias y análisis con `analizar_normalizado.sh` sobre los sitios sin FILTER asignado.
- Se comprobaron 5,000 alelos integrados. ClinVar coincidió con 4 candidatos y con 4,596 registros del intervalo completo. Se validó la unión exacta incluso para dos ALT en una misma posición. Las cinco consultas gnomAD se registraron en JSON con AF conjunta y CADD, y se obtuvo un REVEL máximo con campo `revel_max`. Las anotaciones ausentes se mantuvieron vacías.
- El diagnóstico registró cero SNP o INDEL con información suficiente para VQSR. Los PDFs reúnen cinco fichas, las preguntas finales y el diagnóstico de viabilidad.

Entregables en `.evidencias/tarea-07/entrega/`. El ZIP contiene fuentes reproducibles, tablas, figuras y ambos PDF. Las fuentes completas y VCF grandes se conservan fuera del ZIP. `plot-vcfstats -P` generó las gráficas de sustituciones y longitudes de INDEL. [Ensembl VEP](https://www.ensembl.org/info/docs/tools/vep/script/vep_cache.html) · [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/docs/downloads/) · [gnomAD](https://github.com/broadinstitute/gnomad-browser/blob/main/graphql-api/README.md) · [GATK](https://gatk.broadinstitute.org/hc/en-us/articles/360036858691-VariantRecalibrator)
