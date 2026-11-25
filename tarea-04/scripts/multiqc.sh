#!/usr/bin/env bash
#SBATCH --job-name=multiqc
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=00:10:00
#SBATCH --output=logs/multiqc_%j.out
#SBATCH --error=logs/multiqc_%j.err
set -euxo pipefail
multiqc --module fastqc --force --outdir resultados/multiqc resultados/fastqc_pre resultados/fastqc_post
