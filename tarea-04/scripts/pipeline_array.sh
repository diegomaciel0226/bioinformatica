#!/usr/bin/env bash
#SBATCH --job-name=fastq_pipeline
#SBATCH --array=1-6%2
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=2G
#SBATCH --time=00:20:00
#SBATCH --output=logs/pipeline_%A_%a.out
#SBATCH --error=logs/pipeline_%A_%a.err
set -euo pipefail
printf 'Array=%s tarea=%s\n' "$SLURM_ARRAY_JOB_ID" "$SLURM_ARRAY_TASK_ID"
bash scripts/procesar_fila.sh "$SLURM_ARRAY_TASK_ID"
