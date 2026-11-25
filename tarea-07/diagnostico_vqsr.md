# Práctica 07 · Diagnóstico de VQSR

## Cohorte y alcance

Se examinaron los registros de la mitad central de chr20, GRCh38, en el panel de 3,202 muestras de 1000 Genomes. El intervalo 16,111,042–48,333,125 contiene 787,860 registros, incluidos 690,505 SNP y 96,388 INDEL pequeños. El archivo conserva las llamadas faseadas del proyecto como un panel de referencia.

## Evidencia observada

El script leyó la cabecera regional y comprobó las anotaciones de calidad en los registros. Los campos INFO/QD, INFO/MQ, INFO/FS, INFO/SOR, INFO/MQRankSum, INFO/ReadPosRankSum e INFO/DP no estaban definidos. Cada uno tenía 0 SNP y 0 INDEL con valor presente. El panel de seis anotaciones de calidad también tenía 0 SNP y 0 INDEL con todos los valores. El expediente completo de conteos está en resultados/vqsr_campos.tsv.

El intervalo contenía 786,893 SNP e INDEL normalizados con QUAL y FILTER sin asignar. Los filtros exploratorios PASS literal y QUAL ≥30 devolvieron cero. Esa ausencia de campos no mide la calidad biológica del panel. AC, AN y AF pudieron recalcularse desde genotipos. Estos valores describen conteos poblacionales y no son equivalentes a las anotaciones de evidencia de lectura requeridas para el modelo.

## Conclusión

El VCF suministrado no reúne la evidencia necesaria para entrenar VQSR. Se documentó el diagnóstico sin ajustar un modelo. Para una evaluación posterior se necesitaría una cohorte llamada y genotipada con anotaciones de calidad compatibles, métricas bien pobladas y recursos de entrenamiento y verdad del mismo ensamblaje. Para SNP, la documentación de GATK da como ejemplos HapMap, Omni y SNP de alta confianza de 1000 Genomes, y distingue el papel de dbSNP como conjunto conocido. Para INDEL corresponde un conjunto de verdad compatible como Mills y 1000G gold-standard indels y un modelo separado. El conjunto de entrenamiento y sus anotaciones tendrían que revisarse para la aplicación concreta.

Un modelo con muchos registros y métricas incompletas puede estimar una distribución sesgada o degenerada. El tamaño de la región no permite recuperar dimensiones de calidad nunca informadas. Un filtro fijo sólo es interpretable para campos presentes y con umbrales apropiados.

## Reproducibilidad

Se usaron BCFtools 1.25, el VCF regional indexado y diagnosticar.py. El comando de extracción, los tipos de variantes y el resultado están en el registro procesamiento.log. La especificación de los recursos y anotaciones de referencia se puede consultar en la documentación de GATK VariantRecalibrator y sus ejemplos de SNP e INDEL.
