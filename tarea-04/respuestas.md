# Práctica 04 · SLURM y control de calidad de FASTQ

## Procesamiento y resultados

Se generaron seis muestras de 25,000 pares de 150 pb, con adaptadores y degradación de calidad hacia 3′. El flujo fue SeqKit, FastQC inicial, Trimmomatic PE, SeqKit final, FastQC final y MultiQC. La corrida local integró 24 informes FastQC. En la muestra 01, la media de longitud pasó de 150.0 a 134.1 pb en R1 y a 134.0 pb en R2. En la posición 150, la Q media de R1 pasó de 32.24 a 40.0 entre las lecturas que conservaron esa posición. Los 25,000 pares por muestra sobrevivieron. Los conteos y logs permiten comprobar que recortar bases y descartar lecturas son operaciones distintas.

## Preguntas de análisis

1. **srun y sbatch.** srun lanza un paso en el clúster y puede devolver su salida en la terminal. sbatch registra un script batch para ejecución programada.
2. **squeue y sacct.** squeue muestra el estado de los trabajos en la cola. sacct recupera del historial estados, duración, recursos y nodos.
3. **--cpus-per-task=2.** Solicita dos CPU para cada tarea del trabajo.
4. **--ntasks y --cpus-per-task.** El primero define el número de tareas, el segundo las CPU que recibe cada una.
5. **SLURM_CPUS_PER_TASK.** Permite pasar a FastQC y Trimmomatic el número de hilos asignados por el planificador.
6. **SLURM_ARRAY_TASK_ID.** Es el índice de la tarea concreta dentro del Array.
7. **Vínculo con muestras.tsv.** El índice de 1 a 6 se usa como número de fila. AWK extrae el identificador, R1 y R2 para esa tarea.
8. **%A y %a.** En el patrón de logs, %A es el ID global del Array y %a el índice individual.
9. **--array=1-6%2.** Crea seis tareas con un máximo de dos activas simultáneamente.
10. **FastQC pre y post.** Da una referencia antes de recortar y permite comparar calidad, adaptadores y longitud tras el procesamiento.
11. **ILLUMINACLIP.** Busca coincidencias con el adaptador configurado y recorta la región detectada.
12. **SLIDINGWINDOW:4:20.** Examina ventanas de cuatro bases y recorta cuando la media cae por debajo de Q20.
13. **MINLEN:50.** Descarta las lecturas que miden menos de 50 pb después del recorte.
14. **Paired y unpaired.** Paired guarda lecturas de parejas que sobreviven completas. Unpaired guarda el mate que sobrevive de una pareja incompleta.
15. **MultiQC fuera del Array.** Un único trabajo global evita reportes en competencia y resume todas las muestras juntas.
16. **afterok.** El trabajo dependiente queda habilitado cuando todas las tareas del Array terminan correctamente.
17. **Fallo de una tarea previa.** El requisito afterok se vuelve imposible. El flujo solicita que SLURM cancele el dependiente si la condición es inválida.
18. **Recursos.** SLURM asigna tiempo, CPU, memoria y nodos. FastQC evalúa secuencias con la asignación que recibe.

## Evidencia de programación en el clúster

Docker Desktop ejecutó los servicios del proyecto aislado bioinfo04 con Slurm 26.05.5. `sinfo` reportó c1 y c2 en estado idle. `srun hostname` se ejecutó en c1 y `srun wc -l` devolvió 100,000 líneas del FASTQ compartido.

Los trabajos 3 y 4 validaron el primer batch y el pipeline de una fila. Los trabajos 5–10 completaron el envío por un bucle. Las tareas 11_1 a 11_6 terminaron en 16–20 s por tarea, según sacct. La cola mostró `JobArrayTaskLimit` para tareas en espera. El trabajo MultiQC 12 esperó la dependencia y terminó en 4 s. Todas las asignaciones de esta corrida quedaron en c1. Slurm anunció ocho CPU en cada worker y Docker limitó cada contenedor a dos CPU. Los tiempos observados corresponden a esa asignación y no permiten medir la aceleración entre dos nodos.

MultiQC en el clúster detectó 24 reportes y el verificador confirmó las seis muestras. Se conservaron los registros de Docker, las salidas por tarea y sacct. Los cinco contenedores del ejercicio se detuvieron al terminar la verificación, conservando sus volúmenes.
