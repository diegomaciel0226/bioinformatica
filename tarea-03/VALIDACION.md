# Validación · Tarea 03

Fuente docente: `Tarea 3 - Shell.pdf`, apartados 3.1–3.15. El notebook incluye todas las versiones progresivas de `analizar_estudiantes.sh`, comandos de exploración y redirección, manejo de argumentos, menú y reporte automático.

## Entregable ejecutado

El [notebook exportado de Colab](Tarea_03_Shell_Colab.ipynb) es la copia local más reciente. Pasó `nbformat.validate` y contiene 26 celdas de código con contador de ejecución y salidas guardadas. Se comprobaron las medias 66.09/69.17/68.05 y los conteos 193 y 121 en sus salidas. Su huella SHA-256 es `49059f6fbddbed6c62421c909a06325d8fb28b4a297233fc29c7bbf8b6bd0bd5`.

## Reproducir en Colab

1. En Google Colab, usa **Archivo → Subir notebook** y selecciona [Tarea_03_Shell_Colab.ipynb](Tarea_03_Shell_Colab.ipynb). Conecta un entorno Python 3 con CPU.
2. Usa **Entorno de ejecución → Ejecutar todas**. La primera celda descarga el ZIP oficial de Kaggle y comprueba el SHA-256 del CSV antes de usarlo.
3. Si la descarga falla, extrae `StudentsPerformance.csv` del ZIP de Kaggle. En el panel lateral **Archivos**, sube el CSV con ese nombre a `/content`. Ejecuta todas las celdas de nuevo. El notebook detecta el archivo y lo copia a `proyecto_shell/datos/`. [Ficha de Kaggle](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams)
4. Comprueba que las 26 celdas tengan salidas. El panel **Archivos** debe mostrar `/content/proyecto_shell/resultados/reporte.txt` y `errores.log`. Deja visibles las salidas y usa **Archivo → Descargar → Descargar archivo .ipynb**. Entrega el notebook de Colab y el `.ipynb` que exportaste desde allí. [Guía oficial de Colab](https://research.google.com/colaboratory/faq.html)

## Validación local de la versión para Colab

Se ejecutaron las 26 celdas con Jupyter en WSL por dos vías. La descarga oficial en un directorio vacío y la carga manual del CSV produjeron el mismo `reporte.txt` y `errores.log`. En una prueba separada, un fallo controlado de la descarga mostró el mensaje de carga manual sin dejar un CSV parcial. Se verificó que las celdas posteriores al bloque inicial coincidan con el notebook original y que todos los cálculos sigan en Bash.

Para repetir desde `tarea-03`, instala `requirements-validacion.txt` en un entorno aislado y usa `python scripts/ejecutar_notebook.py Tarea_03_Shell_Colab.ipynb DIRECTORIO_DE_TRABAJO SALIDA.ipynb`. [Notebook con salida local](../.evidencias/tarea-03/cierre.BwhGPg/Tarea_03_Shell_Colab_ejecutada_local.ipynb) · [Verificación](../.evidencias/tarea-03/cierre.BwhGPg/verificacion.log)

## Resultado del ejercicio

Se ejecutaron 26 celdas de código con Jupyter local. El CSV oficial tuvo 1,001 líneas incluyendo encabezado. El SHA-256 es `ade5869dba8b2d3e2b96379359fb2f61cb0308e8394d9b1ba37e174cfe3bee69`. Kaggle devolvió **Unknown** como licencia en la consulta oficial. El archivo de datos se conserva en evidencias. El notebook obtiene el ZIP desde la fuente oficial. [Ficha de Kaggle](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams)

Se calcularon 1,000 estudiantes, medias 66.09/69.17/68.05, 193 con matemáticas ≥80 y 121 con las tres materias ≥80. El menú generó el reporte y mostró el error por opción inválida. La prueba con archivo inexistente devolvió 2. La búsqueda definida por el PDF es literal de subcadenas mediante grep. Incluir las comillas de la categoría en el término permite la coincidencia exacta.

La primera corrida y sus evidencias siguen en `.evidencias/tarea-03/`. [Notebook previo](../.evidencias/tarea-03/Tarea_03_Shell_ejecutada.ipynb)
