# Práctica 05 · Control de calidad FASTQ, SAM y BAM

## Datos y resultados

La referencia experimental tiene 5,000,000 pb en tres cromosomas artificiales. ART generó pares de 150 pb con el perfil HS25, cobertura nominal 3×, inserto medio de 350 pb y SD de 50 pb. Corrida en WSL2 con FastQC 0.13.0 y SAMtools 1.25. El cuadro completo de métricas se conserva en `resultados/comparacion.tsv`, junto a los informes FastQC y BAM.

## Preguntas de análisis

1. **QUAL y MAPQ.** QUAL describe la confianza de cada base. MAPQ describe la confianza del alineador en la ubicación del read.
2. **Lectura de buena calidad y MAPQ bajo.** Una lectura de una región repetida puede coincidir en varias ubicaciones con puntuaciones de alineamiento similares.
3. **Lecturas alineadas.** 100,000 de 100,000 lecturas primarias, el 100.00 %.
4. **Properly paired.** 100,000 de 100,000 registros paired-end, el 100.00 %. La unidad es el registro de lectura individual.
5. **CIGAR 150M.** 150 posiciones participan en operaciones M. M admite tanto coincidencias como discrepancias.
6. **Flags.** 0x4 indica registro no mapeado, 0x100 un alineamiento secundario y 0x800 un suplementario.
7. **Tamaño del inserto.** La media estimada fue 348.3 pb y la SD 48.7 pb. La media quedó 1.7 pb por debajo de los 350 pb simulados.
8. **Depth promedio.** 2.999995× en los cinco millones de posiciones. El promedio incluye las bases sin lecturas.
9. **Depth frente a breadth.** Depth mide lecturas por posición. Breadth mide la proporción de bases que alcanza un umbral. Aquí el 94.66366 % llegó a 1×, el 18.71098 % a 5× y el 0.15006 % a 10×.
10. **Registros retirados.** Cero. Todos los 100,000 registros alcanzaron MAPQ 30 y fueron primarios mapeados.
11. **Cambios en depth.** Permaneció en 2.999995× porque el filtro conservó todos los registros. En una muestra con alineamientos ambiguos, retirar algunos puede bajar la profundidad y mejorar la confianza de la evidencia conservada.
12. **Tamaño de SAM y BAM.** El SAM de texto ocupó 40,105,947 bytes y el BAM 11,845,400 bytes. BAM codifica los registros en binario y emplea compresión por bloques.
13. **Índice BAI.** Permite consultar una región de un BAM ordenado por coordenadas con acceso directo a bloques relevantes. Se verificó una consulta a chr1:100000–101000.
14. **Duplicación.** FastQC contabiliza secuencias repetidas. Identificar duplicados de biblioteca en el alineamiento requiere el contexto posicional de ambos mates y un procedimiento de marcado adecuado. En esta corrida no se ejecutó marcado de duplicados.
15. **Información posterior al mapeo.** Coordenada, hebra, MAPQ, CIGAR, concordancia de mates, inserto observado, discrepancias con la referencia, profundidad y amplitud.

## Interpretación

La referencia aleatoria y la baja ambigüedad produjeron un caso limpio. El error estimado por SAMtools fue 0.001941668 antes y después. El documento del curso propone repeticiones y contaminación como extensión didáctica. La comparación de esta entrega usa el diseño base y sus resultados observados.
