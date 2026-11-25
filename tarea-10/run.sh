#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
salida=${1:-"$src/../.evidencias/tarea-10/proyecto"}
shift "$(( $# > 0 ))"
mkdir -p "$salida"
cp -r "$src"/{Snakefile,Snakefile.repeticiones,config.yaml,config.cuatro.yaml,scripts,envs,profiles} "$salida/"
cd "$salida"
export MPLCONFIGDIR="$PWD/.matplotlib"
export MPLBACKEND=Agg
set -x
snakemake --version
fastqc --version
samtools --version | sed -n '1,2p'
bcftools --version
dot -V
python scripts/generar_datos.py
mkdir -p results/qc_manual results/visualizations
fastqc data/raw/muestra1.fastq.gz --outdir results/qc_manual --threads 2
snakemake -n
snakemake --cores 4 --resources mem_mb=2048 --printshellcmds "$@"
python scripts/validar.py > results/estadisticas_tres.tsv
cat results/estadisticas_tres.tsv
