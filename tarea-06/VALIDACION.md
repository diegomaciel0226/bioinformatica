# Validación · Tarea 06

Fuente docente: `Tarea_6_Variant_Calling_BCFtools_BEDTools.pdf`. Se reconstruyó el generador porque el código del documento está incompleto. La verdad sintética mantiene 250 SNP, 20 inserciones y 20 deleciones, con eventos en regiones únicas y en tres repeticiones deliberadas. Se ejecutó concat. Merge se estudió conceptualmente, como indica la guía para la única muestra.

Desde la raíz, con ART, BWA, SAMtools, BCFtools, HTSlib y BEDTools en PATH:

```bash
bash scripts/registrar_ejecucion.sh .evidencias/tarea-06/ejecucion.log bash tarea-06/run.sh
```

Se verificaron 286 llamadas, 286 TP, 0 FP y 4 FN mediante `bcftools isec -c none`. Recall 0.986207 y F1 0.993056. Las cuatro omisiones cayeron en intervalos repetitivos. Se compararon los registros de llamada por tubería y con BCF intermedio, y se verificó el VCF reconstruido por concat. Las variantes por contexto, el gen más cercano, la cobertura de targets y las fracciones alélicas se conservan en el proyecto.

Evidencia: `.evidencias/tarea-06/ejecucion.log`, `resumen-vaf.log` y `proyecto/`. Entrega: `.evidencias/tarea-06/entrega/`, con PDF de 47 respuestas y proyecto empaquetado.
