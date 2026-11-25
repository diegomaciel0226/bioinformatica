# Práctica 07 · Variantes humanas reales de chr20

## Procedencia y control de calidad

La fuente es el panel faseado de alta cobertura de 1000 Genomes con 3,202 muestras y 1,644,384 registros según el índice de chr20. El FASTA y el GFF3 provienen de Ensembl 115, en GRCh38. Se extrajeron 787,860 registros con posición de inicio entre 16,111,042 y 48,333,125 inclusive. El intervalo contiene 32,222,084 pb. La conversión VCF → BCF → VCF conservó las claves y muestras. Los tamaños fueron 320,799,917, 239,330,150 y 320,799,952 bytes.

La normalización dejó 786,893 registros pequeños, con 690,505 SNP y 96,388 INDEL. La relación Ti/Tv fue 2.06 (464,894/225,611). Esta liberación tiene FILTER y QUAL ausentes en todos esos registros. Se verificaron cero PASS literales y cero QUAL ≥30. El análisis de frecuencia usó el conjunto explícito con FILTER sin asignar y recalculó AC, AN y AF desde los genotipos. Para HG00096 se observaron 25,572 genotipos heterocigotos y 13,680 homocigotos alternativos.

Se observó AF media 0.037553 y mediana 0.000937. El rango fue 0.000312–0.999688. Hubo 619,453 alelos con AF <0.01, el 78.72 %. La distribución de la figura representa el intervalo y la cohorte analizados.

## Anotación por alelo

ClinVar GRCh38, con fecha de fuente 24 de noviembre de 2026, aportó 44,363 registros pequeños en la región y 4,596 coincidencias exactas con 1000 Genomes en el intervalo. Las primeras 5,000 variantes raras según coordenadas recibieron anotación funcional con SnpEff 5.4c y VEP 115.2. Ambas salidas conservaron las 5,000 claves. Cuatro de esas claves coincidieron con ClinVar. En 2,484 alelos ambos programas compartieron al menos un término después de homologar la etiqueta intergénica.

SnpEff usó una base local construida a partir del GFF3 de Ensembl 115 y el FASTA de chr20. VEP usó ese GFF3 indexado en modo local y omitió tipos que su lector no admite, incluidos algunos genes no codificantes. La caché completa de Ensembl 115 medía 25,272,957,721 bytes y quedó fuera del presupuesto. La selección de las primeras 5,000 variantes está sesgada por coordenadas. Se conservan las anotaciones por transcrito y las tablas indican los valores que no estaban disponibles.

## Cinco variantes

**20:16356401 T>C.** AF de 1000 Genomes 0.000468457. Ambos anotadores registraron consecuencias intrónica y missense según transcrito de KIF16B. ClinVar 1213735 indica significado incierto con un remitente y criterios aportados. gnomAD conjunta 0.0000724824, CADD PHRED 15.1 y REVEL máximo 0.054. La evidencia computacional y el registro clínico aportan información de naturaleza distinta.

**20:16367392 C>G.** AF de 1000 Genomes 0.00281074. Ambos programas registraron efectos intrónico y missense según el transcrito de KIF16B. ClinVar 4092198 indica significado incierto con un remitente. gnomAD conjunta 0.000275907 y CADD 12.1. REVEL quedó vacío.

**20:16367512 G>C.** AF de 1000 Genomes 0.00171768. Los anotadores coincidieron en los términos missense e intrónico de KIF16B. ClinVar 871376 indica probablemente benigna, con múltiples remitentes sin conflicto. gnomAD conjunta 0.000597688 y CADD 22.3. Esta variante fue la única de las cinco que alcanzó el criterio exploratorio gnomAD AF <0.01 y CADD ≥20. Ilustra que una puntuación elevada puede coexistir con una interpretación clínica probablemente benigna.

**20:16367663 T>C.** AF de 1000 Genomes 0.000468457. Ambos registraron términos missense e intrónico para KIF16B. ClinVar 2384825 indica significado incierto con un remitente. gnomAD conjunta 0.0000824745 y CADD 17.2. REVEL quedó vacío.

**20:16234500 C>G.** AF de 1000 Genomes 0.000468457. SnpEff indicó intron_variant y splice_acceptor_variant. VEP devolvió intergenic_variant. La diferencia requiere revisar los transcritos no codificantes y qué tipos admite cada lector. No hubo coincidencia en ClinVar. gnomAD conjunta 0.0000262736 y CADD 0.996. La tabla conserva REVEL vacío.

Las cinco consultas externas comprobaron el ensamblaje y el alelo. Los AC/AN conjuntos de gnomAD v4 y los conteos por grupo se conservan en los TSV y las respuestas de origen. CADD y REVEL se obtuvieron de los campos de predicción de gnomAD. El campo REVEL máximo resume puntuaciones disponibles y se anotó sólo cuando el alelo tenía un término missense. Los campos ausentes quedan vacíos.

## Preguntas finales

1. **FASTA y VCF.** FASTA contiene secuencias. VCF contiene diferencias y, si se solicitan, genotipos y anotaciones.
2. **Índice.** Ubica los bloques que contienen registros de un intervalo y evita recorrer todo el archivo.
3. **Coordenada.** Identifica una posición dentro de un contig de un ensamblaje. VCF cuenta desde uno.
4. **Densidad.** La distribución de lecturas, repeticiones, mutaciones y filtros varía a lo largo del cromosoma.
5. **VCF y BCF.** Representan variantes en texto y en un formato binario tipado, respectivamente.
6. **Normalización.** Verifica REF y estandariza la representación de alelos, incluida la posición de INDEL.
7. **Multialélicos.** Una fila por ALT facilita comparar e integrar cada alelo con precisión.
8. **QUAL, DP, MQ, GQ.** Miden calidad de llamada del sitio, profundidad, calidad de mapeo y confianza del genotipo individual, respectivamente.
9. **Campos ausentes.** Exigen distinguir falta de información de cero observado o de un filtro fallido.
10. **Genotipos.** Un heterocigoto presenta alelos diferentes. Un homocigoto alternativo presenta copias del mismo ALT.
11. **Frecuencia alélica.** AF = AC/AN, donde AC cuenta ALT y AN alelos llamados.
12. **Ti/Tv.** Es la proporción de sustituciones dentro de la misma familia de bases frente a sustituciones entre familias.
13. **Consecuencias múltiples.** Una coordenada puede caer en regiones distintas de isoformas del mismo gen o de genes solapados.
14. **SnpEff y VEP.** Pueden diferir por modelos, tipos de características admitidos y reglas para asignar términos.
15. **ClinVar.** Agrega clasificaciones remitidas y su nivel de revisión. SnpEff predice efectos a partir de modelos.
16. **1000 Genomes y gnomAD.** Tienen tamaños muestrales, composiciones, coberturas y filtros diferentes.
17. **CADD y REVEL.** Son predictores con alcances y sesgos. REVEL se usa para missense y ninguno sustituye la evidencia clínica.
18. **Clave de unión.** Los dos alelos ALT de un mismo sitio pueden tener consecuencias y clasificaciones distintas.
19. **Hard filtering y VQSR.** El primero aplica umbrales explícitos. El segundo ajusta un modelo con campos cuantitativos y recursos de entrenamiento.
20. **Tamaño del intervalo.** La extensión no aporta por sí sola métricas de calidad ni ejemplos de entrenamiento representativos.

## Fuentes

1000 Genomes, panel faseado de alta cobertura del 22 de abril de 2022. Ensembl 115, Homo sapiens GRCh38, FASTA y GFF3 específicos de chr20. ClinVar, VCF GRCh38 de la descarga del 24 de noviembre de 2026. gnomAD v4, consulta GraphQL de los cinco alelos exactos. Las URL y sus límites están en fuentes.tsv. Los detalles de integridad y reproducción figuran en VALIDACION.md.
