#!/usr/bin/env bash
#SBATCH --job-name=fastq
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=2G
#SBATCH --time=00:20:00
#SBATCH --output=logs/fastq_%j.out
#SBATCH --error=logs/fastq_%j.err
set -euo pipefail
fila=${1:?Indica la fila de muestras.tsv}
stage=${2:-todo}
threads=${SLURM_CPUS_PER_TASK:-2}
IFS=$'\t' read -r muestra r1 r2 < <(awk -F '\t' -v fila="$fila" 'NR==fila && NF==3 {print}' muestras.tsv)
[[ -s $r1 && -s $r2 ]]
printf 'Fila=%s muestra=%s nodo=%s job=%s task=%s threads=%s\n' \
    "$fila" "$muestra" "$(hostname)" "${SLURM_JOB_ID:-local}" "${SLURM_ARRAY_TASK_ID:--}" "$threads"
paired=( "resultados/trimmed/${muestra}_R1_paired.fastq" "resultados/trimmed/${muestra}_R2_paired.fastq" )
mkdir -p resultados/{seqkit,fastqc_pre,trimmed,fastqc_post}
set -x
case "$stage" in
    pre|trim|post|todo) ;;
    *) printf 'Etapa desconocida: %s\n' "$stage" >&2; exit 2 ;;
esac
if [[ $stage == pre || $stage == todo ]]; then
    seqkit stats -T "$r1" "$r2" > "resultados/seqkit/${muestra}_antes.tsv"
    fastqc --threads "$threads" --outdir resultados/fastqc_pre "$r1" "$r2"
fi
if [[ $stage == trim || $stage == todo ]]; then
    trimmomatic PE -phred33 -threads "$threads" "$r1" "$r2" \
        "${paired[0]}" "resultados/trimmed/${muestra}_R1_unpaired.fastq" \
        "${paired[1]}" "resultados/trimmed/${muestra}_R2_unpaired.fastq" \
        ILLUMINACLIP:config/adaptadores.fa:2:30:10 LEADING:20 TRAILING:20 \
        SLIDINGWINDOW:4:20 MINLEN:50
fi
if [[ $stage == post || $stage == todo ]]; then
    seqkit stats -T "${paired[@]}" > "resultados/seqkit/${muestra}_despues.tsv"
    fastqc --threads "$threads" --outdir resultados/fastqc_post "${paired[@]}"
fi
