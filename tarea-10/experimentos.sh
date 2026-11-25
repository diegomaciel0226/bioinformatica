#!/usr/bin/env bash
# Ejecutar después de run.sh. El proyecto de experimentos es la copia de evidencias.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
project=${1:-"$src/../.evidencias/tarea-10/proyecto"}
cd "$project"
parent=$(cd .. && pwd)
export XDG_CACHE_HOME=${XDG_CACHE_HOME:-"$parent/cache"}
export MPLCONFIGDIR="$PWD/.matplotlib"
export MPLBACKEND=Agg
export LC_ALL=C
evid="$parent/experimentos"
registrar="$src/../scripts/registrar_ejecucion.sh"
if [[ ! -f $registrar ]]; then
    registrar="$src/scripts/registrar_ejecucion.sh"
fi
mkdir -p "$evid" results/visualizations
log() {
    local file=$1
    shift
    bash "$registrar" "$evid/$file.log" "$@"
}
snakemake_args=(--cores 4 --resources mem_mb=2048)
log actualizado snakemake -n
log sin_cambios snakemake "${snakemake_args[@]}"
grep -Eq 'Nothing to be done' "$evid/sin_cambios.log"

# Quitar sólo archivos creados por el ejercicio, conservando copias para comprobar.
marca() { stat -c '%y' "$1"; }
reconstruir() {
    local etiqueta=$1 file=$2
    cp -p "$file" "$evid/$etiqueta.original"
    mv -f "$file" "$evid/$etiqueta.apartado"
    log "${etiqueta}_plan" snakemake -n
    log "$etiqueta" snakemake "${snakemake_args[@]}"
    test -s "$file"
}
original_bam=$(marca results/alignment/muestra2.bam)
reconstruir falta_bai results/alignment/muestra2.bam.bai
[[ $(marca results/alignment/muestra2.bam) == "$original_bam" ]]
reconstruir falta_grafica results/visualizations/muestra3_coverage.png
reconstruir falta_mapq results/statistics/muestra1_mapq.txt
cmp "$evid/falta_mapq.original" results/statistics/muestra1_mapq.txt

cp -p data/raw/muestra1.fastq.gz "$evid/muestra1.original.fastq.gz"
touch data/raw/muestra1.fastq.gz
log touch_fastq_plan snakemake -n
log touch_fastq snakemake "${snakemake_args[@]}"
untouched_bam=$(marca results/alignment/muestra2.bam)
previous_mapq=$(marca results/statistics/muestra1_mapq.txt)
# Cambiar una calidad dentro de un registro, conservando la secuencia y longitud.
log editar_fastq python -c 'import gzip; from pathlib import Path; p=Path("data/raw/muestra1.fastq.gz"); lines=gzip.decompress(p.read_bytes()).splitlines(keepends=True); lines[3]=b"H"+lines[3][1:]; p.write_bytes(gzip.compress(b"".join(lines),mtime=0))'
log cambio_fastq_plan snakemake -n
log cambio_fastq snakemake "${snakemake_args[@]}"
[[ $(marca results/alignment/muestra2.bam) == "$untouched_bam" ]]
[[ $(marca results/statistics/muestra1_mapq.txt) != "$previous_mapq" ]]
log validar_modificado python scripts/validar.py

printf 'fastqc_threads: 1\n' > "$evid/config-un-hilo.yaml"
log configuracion snakemake -n --configfile "$evid/config-un-hilo.yaml"
sed 's/samtools flagstat {input:q}/samtools flagstat -@ 0 {input:q}/' Snakefile > Snakefile.codigo_experimento
log cambio_codigo snakemake -n --rerun-triggers code -s Snakefile.codigo_experimento
log forzado_flagstat_plan snakemake -n -R flagstat
log forzado_total_plan snakemake -n -F
log forzado_flagstat snakemake -R flagstat "${snakemake_args[@]}"

log repeticiones_datos python scripts/generar_repeticiones.py
log repeticiones snakemake -s Snakefile.repeticiones --cores 4
for file in results/repeticiones/*.conteo.txt; do test "$(cat "$file")" -eq 3; done
test "$(find results/repeticiones -name '*.conteo.txt' | wc -l)" -eq 6
snakemake -s Snakefile.repeticiones --forceall --dag > "$evid/repeticiones.dot" 2> "$evid/repeticiones-dag.log"
dot -Tpng "$evid/repeticiones.dot" -o results/visualizations/dag_repeticiones.png

for graph in dag rulegraph filegraph; do
    snakemake --forceall --"$graph" > "$evid/$graph.dot" 2> "$evid/$graph.log"
    if [[ $graph == filegraph ]]; then
        dot -Tsvg "$evid/$graph.dot" -o results/visualizations/archivos.svg
    else
        dot -Tpng "$evid/$graph.dot" -o "results/visualizations/$graph.png"
    fi
done
printf 'experimento\trecurso\ttiempo_s\n' > "$evid/tiempos.tsv"
medir() {
    local grupo=$1 nivel=$2
    shift 2
    log "${grupo}_$nivel" /usr/bin/time -f '%e' -o "$evid/${grupo}_$nivel.segundos" snakemake "$@"
    printf '%s\t%s\t%s\n' "$grupo" "$nivel" "$(cat "$evid/${grupo}_$nivel.segundos")" >> "$evid/tiempos.tsv"
}
for cores in 1 2 4; do medir cores "$cores" -R fastqc --cores "$cores"; done
for memory in 1024 2048; do medir memoria "$memory" -R align --cores 4 --resources "mem_mb=$memory"; done

# Restaurar los bytes originales antes de probar la cuarta muestra.
cp "$evid/muestra1.original.fastq.gz" data/raw/muestra1.fastq.gz
log restaurar_fastq snakemake "${snakemake_args[@]}"
log datos_cuatro python scripts/generar_datos.py --cuatro
log plan_cuatro snakemake -n --configfile config.cuatro.yaml
snakemake --configfile config.cuatro.yaml --forceall --dag > "$evid/dag-cuatro.dot" 2> "$evid/dag-cuatro.log"
dot -Tpng "$evid/dag-cuatro.dot" -o results/visualizations/dag_cuatro.png
log cuatro snakemake "${snakemake_args[@]}" --configfile config.cuatro.yaml
python scripts/validar.py > results/estadisticas_cuatro.tsv
cat results/estadisticas_cuatro.tsv "$evid/tiempos.tsv"
