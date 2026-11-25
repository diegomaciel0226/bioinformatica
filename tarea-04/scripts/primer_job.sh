#!/usr/bin/env bash
#SBATCH --job-name=primer_fastq
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=500M
#SBATCH --time=00:05:00
#SBATCH --output=logs/primer_fastq_%j.out
#SBATCH --error=logs/primer_fastq_%j.err
set -euo pipefail
printf 'Job ID: %s\nNodo: %s\nCPUs asignadas: %s\n' "$SLURM_JOB_ID" "$(hostname)" "$SLURM_CPUS_PER_TASK"
seqkit stats datos/sample01_R1.fastq
