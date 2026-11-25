# Validación · Tarea 08

Fuente docente: `Practica_08_NCBI_Eutilities_TP53.txt`, apartados 0–17. El programa busca el Gene ID 7157, verifica el XML contra TP53 humano, sigue enlaces hacia nuccore y protein, sube IDs con POST, pagina EFetch y comprueba EPost/History Server en Gene.

Se conservó el criterio docente en el archivo principal: `tp53_proteins.fasta` incluye los registros proteicos recuperados, y `tp53_proteins_refseq.fasta` limita a NP_/XP_. Los dos archivos de tabla usan esas accesiones RefSeq. Su producto cartesiano es didáctico y no verifica un vínculo biológico mRNA → proteína. [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25499/)

## Corrida real verificada

La consulta y la validación se completaron en WSL el 24 de noviembre de 2026. Los dos XML confirmaron **TP53 humano, Gene ID 7157**, y tuvieron la misma huella SHA-256. Se recuperaron 25 mRNA RefSeq, 1,436 registros proteicos en total y 25 proteínas RefSeq. Las tablas CSV y TSV contienen exactamente 625 filas de datos. Se detectaron las accesiones de referencia `NM_000546.6` y `NP_000537.3`. [Ejecución real](../.evidencias/tarea-08/ejecucion-viva.tcWNXY/ejecucion.log) · [Validación de la corrida](../.evidencias/tarea-08/ejecucion-viva.tcWNXY/validacion.log)

Desde la raíz, con `bioinfo` activo, se comprobó otra vez el contenido local sin consultar a NCBI.

```bash
python tarea-08/validar_resultados.py .evidencias/tarea-08/ejecucion-viva.tcWNXY/ncbi_results
unzip -tq .evidencias/tarea-08/entrega/entrega_tp53.zip
```

El archivo de entrega contiene `ncbi_eutilities.py`, los dos FASTA y las dos tablas que pide el enunciado. También conserva el FASTA complementario con las 25 proteínas RefSeq, los logs y el manifiesto de huellas. Los XML íntegros permanecen en la carpeta original de la corrida. Se inspeccionaron todos los miembros del ZIP en busca de direcciones de correo. [ZIP definitivo](../.evidencias/tarea-08/entrega/entrega_tp53.zip) · [Revisión local](../.evidencias/tarea-08/entrega/revision_local.log) · [Empaquetado](../.evidencias/tarea-08/entrega/empaquetado.log)

## Pruebas previas

```bash
PYTHONPATH=tarea-08 python -m unittest discover -s tarea-08/tests -v
env -u NCBI_EMAIL python tarea-08/ncbi_eutilities.py
```

Las pruebas de fixtures verificaron la paginación, filtrado, dos formas de EFetch y contenido TSV/CSV. La ejecución sin entorno devolvió 1 antes de consultar. La comprobación de conectividad EInfo obtuvo HTTP 200. No había `NCBI_EMAIL` configurado y no se produjeron datos reales de TP53. Evidencias en `.evidencias/tarea-08/`: `pruebas.log`, `conectividad.log` y `correo.log`.

Antes de la corrida real, `NCBI_EMAIL` no estaba exportada al proceso del agente. La sonda EInfo respondió HTTP 200. Las pruebas con fixtures confirmaron que el verificador acepta resultados consistentes y rechaza un CSV alterado. [Disponibilidad previa](../.evidencias/tarea-08/cierre.jKhBnR/disponibilidad.log) · [Pruebas](../.evidencias/tarea-08/cierre.jKhBnR/pruebas-fixtures.log)

## Para reproducir una corrida nueva

Ejecuta estos comandos en la misma terminal WSL donde configuraste el correo. El script usa la variable exportada y, si falta en esa terminal, te pide el correo con entrada oculta. El valor se pasa mediante el entorno del proceso, fuera de los archivos y los argumentos que registra la bitácora.

```bash
cd ~/proyectos/bioinformatica
micromamba activate bioinfo
export NCBI_EMAIL
bash tarea-08/ejecutar_en_vivo.sh
```

El script imprime la carpeta nueva `.evidencias/tarea-08/ejecucion-viva.*/`. Ahí quedan `ejecucion.log` y `validacion.log`. El verificador comprueba los dos XML de TP53 humano, los FASTA con accesiones únicas y no vacías, y la concordancia exacta del producto cartesiano en CSV y TSV. Si ambos comandos terminan con código cero, entrega `tarea-08/ncbi_eutilities.py` junto con `tp53_mrna.fasta`, `tp53_proteins.fasta` y `tp53_gene_mrna_protein_table.csv` y `.tsv` de `ncbi_results/`. Conserva los dos XML en evidencias.
