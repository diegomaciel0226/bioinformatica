# Práctica 10 · Pipeline genómico con Snakemake

## Diseño y validación

Se generó una referencia de 10,000 pb y tres FASTQ deterministas con 2,000 lecturas de 150 pb cada uno, con calidad asignada Q40 según Phred+33. El pipeline separó FastQC del alineamiento. Un único índice BWA se compartió entre muestras y el índice FASTA .fai se declaró como requisito de BCFtools. Los BAM ordenados produjeron estadísticas, VCF haploides indexados y gráficas.

Se detectó exactamente el alelo previsto en cada muestra. Muestra1 tuvo T>A en 1500, muestra2 G>A en 4200 y muestra3 T>A en 7800. La ampliación agregó A>C en 9200 para muestra4. Todas tuvieron 2,000 lecturas primarias mapeadas, MAPQ medio 60.000 y 2,000 MAPQ ≥30. Se excluyeron registros no mapeados, secundarios, suplementarios y MAPQ 255, que representa una estimación ausente. El denominador de la media es el número de registros primarios mapeados con MAPQ disponible.

La cobertura media fue 30.0× para cada muestra. Hubo 2, 14, 25 y 22 posiciones sin cobertura en las muestras 1–4, respectivamente. Los máximos fueron 46×, 46×, 50× y 50×. La distribución espacial es variable, en especial en los extremos de la referencia. La profundidad total incluye lecturas que pueden apoyar REF u otros alelos. Con cobertura baja, la evidencia para distinguir esas posibilidades disminuye.

Los reportes FastQC 0.13.0 mostraron 2,000 lecturas, longitud 150 y GC global del 50 %. La distribución de GC por lectura recibió una advertencia en las muestras 1–3. Las cuatro presentaron advertencia por secuencias sobrerrepresentadas, coherente con lecturas muestreadas de una referencia corta y de calidad uniforme. FastQC 0.12.1 interpretó las calidades uniformes con otro desplazamiento en la primera corrida Conda. Se repitió con 0.13.0 y los módulos de calidad coincidieron con la ejecución local.

## Grafo, wildcards y configuración

El flujo de tres muestras tuvo 30 trabajos, incluido el objetivo all. El DAG muestra instancias, el grafo de reglas agrupa los tipos de trabajo y el grafo de archivos muestra el detalle de las entradas y salidas. Se ejecutaron las seis combinaciones del ejercicio de dos wildcards y cada conteo devolvió tres líneas. Si falta una entrada sin regla que la genere, Snakemake señala una dependencia ausente al planificar. Una cuarta muestra con dos repeticiones daría ocho instancias de contar.

La configuración externa permite ajustar muestras, hilos y memoria manteniendo las rutas de dependencia. La cuarta muestra se añadió con una configuración adicional, usando el índice existente. Desde el estado actualizado el plan agregó nueve trabajos ejecutables de muestra4 y el objetivo all. En un clúster, FastQC y los alineamientos habilitados pueden ocupar nodos diferentes. Cada llamada a variantes espera el BAM, BAI y FAI. Los nodos deben ver los FASTQ, la referencia y los resultados compartidos. El perfil SLURM es conceptual.

## Reconstrucción y paralelismo

Una ejecución sin cambios informó que no había trabajos pendientes. Al apartar el BAI de muestra2 se regeneraron índice, llamada, cobertura, índice de VCF y gráficas asociadas. Se verificó que el BAM se conservara. Apartar una gráfica regeneró ambas salidas de visualize de muestra3. Apartar un MAPQ regeneró sólo mapping_quality para muestra1, con el mismo contenido.

Actualizar sólo la fecha del FASTQ no provocó reconstrucción en Snakemake 9.22.0. Cambiar un carácter de calidad provocó nueve trabajos de muestra1 y conservó el BAM de muestra2. Cambiar el código de flagstat hizo que el plan mostrara los tres flagstat. Forzar flagstat planificó tres trabajos más all frente a 29 trabajos más all del forzado completo. Se ejecutó el forzado selectivo.

FastQC forzado tardó 8.32 s con 1 núcleo, 12.42 s con 2 y 6.35 s con 4. Forzar align con cuatro núcleos tardó 5.99 s con 1,024 MB declarados y 4.83 s con 2,048 MB. Son mediciones únicas en WSL2. La inicialización de FastQC y la actividad concurrente limitan la interpretación. El número de núcleos, los hilos por trabajo y la memoria declarada condicionan cuántos trabajos puede planificar Snakemake simultáneamente.

## Reproducibilidad

Se crearon y usaron los cuatro entornos Conda declarados para FastQC, alineamiento, variantes y visualización. La corrida incluyó 30 trabajos y validó los alelos y MAPQ. Se observó una advertencia de tipo INFO/MQ al leer con BCFtools 1.25 VCF de la corrida Conda con 1.23. La consulta por índice y los conteos se completaron. El ZIP contiene los FASTQ/FASTA sintéticos, BAM, VCF, estadísticas, gráficos, cuatro capturas reales y los archivos de configuración. Los tiempos provienen de los logs del experimento.
