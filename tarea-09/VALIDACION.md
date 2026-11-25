# Validación · Tarea 09

## Cierre tras la auditoría externa

**La práctica original sigue pendiente.** Los dos enunciados piden recuperar genomas completos de coronavirus, comparar regiones de virus de distintos hospedadores y vincular las diferencias con adaptación. Ese flujo quedó fuera del trabajo realizado. El código y el ZIP vegetal se conservan como experimento separado. Presenta ese material como adaptación únicamente si el docente lo autoriza.

## Experimento vegetal

Fuentes docentes: `Blast_Eutilities_Covid_Bash.pdf` y `Blast_Eutilities_Covid_Python.pdf`. La adaptación se limitó al procesamiento comparativo de secuencias vegetales. Las fuentes son tres cloroplastos publicados en ENA, accesiones AP000423.1, AP006728.1 y X86563.2. [ENA Browser](https://www.ebi.ac.uk/ena/browser/)

Los dos programas leyeron FASTA y EMBL verificados, extrajeron la CDS de rbcL, construyeron una base BLAST, alinearon en ambos sentidos y trasladaron los extremos de los alineamientos al cloroplasto. Las tablas `genes.tsv`, `mapeo.tsv` y `similitudes.tsv` coincidieron byte por byte. La primera prueba Python reveló nombres taxonómicos distintos en las cabeceras y en EMBL para dos registros. Se verificó la accesión versionada, la longitud y la identidad de secuencia entre ambos formatos.

## Reproducir con bioinfo

```bash
bash tarea-09/comparar_cloroplastos.sh
python tarea-09/comparar_cloroplastos.py
```

Los comandos usan los registros reales en `.evidencias/tarea-09/fuentes-ena`. Las URL y hashes están en `descarga.log`. El modo Python `--ncbi` consulta sólo esas tres accesiones vegetales mediante ESearch/EFetch y exige un `NCBI_EMAIL` real. La ejecución evaluada usó ENA. La alternativa Bash usa `bash tarea-09/descargar_edirect.sh` y `bash tarea-09/comparar_cloroplastos.sh .evidencias/tarea-09/fuentes-edirect .evidencias/tarea-09/bash-edirect`. Se verificó la comprobación local de correo y las consultas en vivo quedan pendientes.

Entregable adaptado con las dos implementaciones, resultados reales y análisis en `.evidencias/tarea-09/entrega/`. La actividad original con coronavirus no se ejecutó. Para usar la adaptación como entrega, confirma con el profesor si acepta el cambio de organismo.
