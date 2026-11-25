#!/usr/bin/env bash
set -euo pipefail
mode=${1:-local}
mkdir -p logs .cache
export XDG_CACHE_HOME="$PWD/.cache"
export MPLCONFIGDIR="$PWD/.cache/matplotlib"
set -x
date -Is
hostname
python --version
seqkit version
fastqc --version
trimmomatic -version
multiqc --version
if [[ $mode == slurm ]]; then
    sinfo
    sinfo -N -o '%N %c %m %t'
    scontrol show node c1
    scontrol show node c2
fi
python scripts/generar_fastq.py
ls -lh datos
head -n 8 datos/sample01_R1.fastq
wc -l datos/sample01_R1.fastq
echo "$(( $(wc -l < datos/sample01_R1.fastq) / 4 ))"
seqkit stats datos/sample01_R1.fastq
bash scripts/mostrar_muestra.sh sample03
awk -F '\t' 'NR==3 {print $1,$2,$3}' muestras.tsv

# En ambos modos se realizan las etapas manuales sobre la primera muestra.
for etapa in pre trim post; do
    bash scripts/procesar_fila.sh 1 "$etapa" > "logs/manual_${etapa}.log" 2>&1
done

wait_job() {
    local job=$1 state start=$SECONDS
    local columns=JobID,JobName,State,Elapsed,ReqCPUS,AllocCPUS,NodeList
    while true; do
        squeue -j "$job" -o '%.18i %.18j %.2t %.18R'
        state=$(sacct -nPX -j "$job" -o State)
        if [[ -n $state ]] && ! awk -F '|' '$1 !~ /^COMPLETED$/ { n++ } END { exit !n }' <<< "$state"; then
            sacct -j "$job" -o "$columns"
            return 0
        fi
        if (( SECONDS - start > 300 )); then
            sacct -j "$job" -o "$columns"
            return 1
        fi
        if [[ -n $state && -z $(squeue -hj "$job") ]] &&
            grep -Eq 'FAILED|CANCELLED|TIMEOUT|OUT_OF_MEMORY|NODE_FAIL' <<< "$state"; then
            sacct -j "$job" -o "$columns"
            return 1
        fi
        sleep 2
    done
}

if [[ $mode == local ]]; then
    for fila in {1..6}; do bash scripts/procesar_fila.sh "$fila" > "logs/local_${fila}.log" 2>&1; done
    bash scripts/multiqc.sh
elif [[ $mode == slurm ]]; then
    srun hostname
    srun wc -l datos/sample01_R1.fastq
    sbatch --wait scripts/primer_job.sh
    sbatch --wait scripts/procesar_fila.sh 1
    # Prueba independiente de envío por for y directorios separados para el Array.
    mkdir -p resultados/ejercicio_for
    for fila in {1..6}; do
        sbatch --wait scripts/procesar_fila.sh "$fila"
    done
    array=$(sbatch --parsable scripts/pipeline_array.sh)
    array=${array%%;*}
    report=$(sbatch --parsable --kill-on-invalid-dep=yes --dependency="afterok:$array" scripts/multiqc.sh)
    report=${report%%;*}
    printf 'Array=%s MultiQC=%s\n' "$array" "$report" | tee logs/jobs.tsv
    squeue --array -j "$array,$report" -o '%.18i %.20j %.2t %.18R'
    wait_job "$array"
    wait_job "$report"
else
    exit 2
fi
python scripts/validar.py
