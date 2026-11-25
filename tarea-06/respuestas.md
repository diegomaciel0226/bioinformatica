# Práctica 06 · Llamado de variantes con BCFtools y BEDTools

## Diseño y resultados

El fragmento del generador en el PDF estaba concatenado e incompleto. Se reconstruyó un cromosoma artificial de 500,000 pb con tres copias idénticas de 1 kb, dos haplotipos y 290 alelos conocidos. ART aportó aproximadamente 10× por haplotipo. Se compararon alelos normalizados por CHROM, POS, REF y ALT.

Se observaron 286 registros crudos y 286 normalizados, con 247 SNP, 39 INDEL, cero multialélicos y Ti/Tv 0.62 (95/152). La llamada con BCF intermedio y la llamada por tubería produjeron exactamente los mismos registros. El resultado de concat reprodujo los registros del VCF normalizado.

La comparación observada dio **TP 286, FP 0 y FN 4**. Precisión 1.000000, recall 0.986207 y F1 0.993056. Los cuatro alelos omitidos se ubicaron en las copias repetidas, un contexto compatible con ambigüedad de mapeo. El VCF normalizado tuvo 161 solapamientos con genes, 52 con exones, 63 con targets y 8 con repeticiones, contados sin duplicar cada variante. Otras 278 variantes quedaron fuera de repeticiones.

## Preguntas de análisis

1. **Datos sintéticos.** Permiten comprobar llamadas contra una verdad conocida y reproducir la entrada.
2. **VCF de verdad.** Guarda alelos y genotipos introducidos que sirven para calcular TP, FP y FN.
3. **Dos haplotipos.** Representan las dos copias cromosómicas de una muestra diploide.
4. **VAF esperada.** Aproximadamente 0.5 para 0/1 y 1 para 1/1, con variación de muestreo.
5. **Referencia de alineamiento.** La referencia común deja visibles las diferencias de ambos haplotipos y fija sus coordenadas.
6. **Ordenar BAM.** Organiza por contig y coordenada, lo que permite indexar y recorrer las lecturas por posición.
7. **Índice BAI.** Localiza los bloques de BAM correspondientes a regiones.
8. **Un desacuerdo aislado.** Puede resultar de error de secuenciación, colocación ambigua o ruido de muestreo.
9. **mpileup.** Reúne evidencia por sitio y calcula verosimilitudes y profundidades.
10. **mpileup y call.** El primero resume evidencia, el segundo infiere genotipos y decide qué sitios informar.
11. **VCF y BCF.** Representan variantes y genotipos como texto tabulado y datos binarios, respectivamente.
12. **BCF intermedio.** Conserva evidencia de una etapa repetible y evita conversiones de texto entre herramientas. Una tubería ahorra escritura cuando no se necesita conservarlo.
13. **DP.** Profundidad de lectura en el sitio o por muestra, de acuerdo con la definición INFO o FORMAT.
14. **AD.** Conteos de lecturas por alelo en el orden REF y ALT.
15. **ADF y ADR.** Los mismos conteos desglosados por orientación forward y reverse.
16. **VAF.** Fracción de lecturas informativas que apoyan ALT. En sitios bialélicos se calculó como AD_ALT/(AD_REF+AD_ALT).
17. **Tres niveles de calidad.** Base Quality estima confianza en una base, MAPQ en su ubicación de mapeo y QUAL en la llamada del sitio.
18. **BGZF.** La compresión en bloques reduce tamaño y permite búsqueda aleatoria junto con un índice.
19. **Índice de VCF.** Acelera el acceso a intervalos sin recorrer el archivo completo.
20. **view y query.** view conserva o cambia la representación de registros VCF/BCF. query exporta columnas y campos con un formato definido.
21. **-i y -e.** -i conserva las coincidencias de la expresión y -e las excluye.
22. **stats.** Incluye recuentos por clase, multialélicos y transiciones/transversiones, entre otros.
23. **Transición.** A↔G o C↔T, dentro de la misma clase de base.
24. **Transversión.** Sustitución entre purina y pirimidina, por ejemplo A↔C.
25. **Ti/Tv.** Cociente entre el número de transiciones y de transversiones.
26. **Ti/Tv sintética.** La generación aleatoria omite mecanismos mutacionales, selección y composición poblacional.
27. **Multialélico.** Registro con más de un alelo ALT.
28. **Separación.** Permite comparar, contar y anotar cada alelo por su propia clave.
29. **Representaciones de un INDEL.** En repeticiones consecutivas puede desplazarse el anclaje y describir el mismo cambio.
30. **Normalización.** Comprueba REF y estandariza la representación. Aquí también separa multialélicos.
31. **Calidad y normalización.** La operación cambia la representación y conserva la evidencia disponible.
32. **Normalizar verdad.** Permite comparar el mismo evento mediante coordenadas y alelos equivalentes.
33. **isec.** Encuentra intersecciones y conjuntos exclusivos. Se usó compatibilidad exacta con -c none.
34. **TP, FP y FN.** TP fueron los 286 alelos compartidos, FP los 0 exclusivos de las llamadas y FN los 4 exclusivos de la verdad.
35. **Precisión y recall.** Precisión es TP/(TP+FP). Recall es TP/(TP+FN).
36. **Más variantes.** Un número mayor puede aumentar los FP. Hay que evaluar los alelos concretos.
37. **Coordenadas.** VCF tiene POS desde uno. BED usa base cero y extremo derecho excluido.
38. **intersect.** Identifica solapamientos de variantes con intervalos de genes, exones, targets o repeticiones.
39. **intersect -v.** Selecciona las variantes sin solapamiento.
40. **Regiones repetitivas.** Las lecturas pueden ajustarse a varias copias y contribuir menos evidencia inequívoca.
41. **closest.** Informa el intervalo más cercano y su distancia con -d. Puede devolver todos los empates.
42. **Orden para closest.** El algoritmo compara coordenadas en avance, con contigs y posiciones ordenados de la misma forma en ambas entradas.
43. **Distancia cero.** La variante y la región se solapan.
44. **Región sin llamadas.** Puede carecer de variantes detectables o de lecturas y evidencia suficientes para llamarlas.
45. **coverage.** Cuantifica bases cubiertas en cada target y da contexto a la ausencia de llamadas.
46. **concat y merge.** concat concatena regiones de las mismas muestras. merge combina columnas de muestras distintas. Se ejecutó concat y se verificó su resultado. merge se estudió conceptualmente con una sola muestra, como pide el PDF.
47. **Confianza de llamadas.** Aún hacen falta criterios de calidad, profundidad, orientación y contexto. La precisión observada corresponde a este conjunto sintético.

## Criterios de comparación

La mediana de VAF fue 0.500000 en 182 heterocigotas llamadas y 1.000000 en 104 homocigotas alternativas. Los conteos evaluaron presencia del alelo. Un genotipo requiere una comparación adicional para evaluar su concordancia. La selección QUAL ≥30 y FORMAT/DP ≥10 se ejecutó como ejercicio de expresión. Las métricas principales corresponden al VCF normalizado antes de un filtrado formal.
