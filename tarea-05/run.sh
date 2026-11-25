#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
salida=${1:-"$src/../.evidencias/tarea-05/proyecto"}
mkdir -p "$salida"
cd "$salida"
mkdir -p referencia fastq fastqc sam bam qc_bam resultados
export LC_ALL=C
set -x
python --version
# ART imprime ayuda y devuelve un código distinto de cero al invocarlo sin FASTA.
{ art_illumina --help || true; } | sed -n '1,15p'
{ bwa || true; } 2>&1 | sed -n '1,6p'
samtools --version | sed -n '1,2p'
fastqc --version
python "$src/scripts/generar_referencia.py"
art_illumina -ss HS25 -i referencia/reference.fa -p -l 150 -f 3 -m 350 -s 50 -rs 42 -o fastq/sample_
head -n 8 fastq/sample_1.fq
fastqc -t 2 --outdir fastqc fastq/sample_{1,2}.fq
bwa index referencia/reference.fa
samtools faidx referencia/reference.fa
bwa mem -t 2 referencia/reference.fa fastq/sample_1.fq fastq/sample_2.fq > sam/sample.sam
head -n 20 sam/sample.sam
awk '!/^@/{print $1,$3,$4,$5,$6; if (++n==10) exit}' sam/sample.sam
samtools view -b -o bam/sample.bam sam/sample.sam
stat -c '%n %s bytes' sam/sample.sam bam/sample.bam
od -An -tx1 -N16 bam/sample.bam
samtools sort -o bam/sample.sorted.bam bam/sample.bam
samtools index bam/sample.sorted.bam
samtools quickcheck bam/sample.sorted.bam
samtools view bam/sample.sorted.bam chr1:100000-101000 > qc_bam/region.sam
samtools view -b -q 30 -o bam/sample.mapq30.bam bam/sample.sorted.bam
samtools view -b -q 30 -F 2308 -o bam/sample.filtered.bam bam/sample.sorted.bam
samtools sort -o bam/sample.filtered.sorted.bam bam/sample.filtered.bam
samtools index bam/sample.filtered.sorted.bam
samtools quickcheck bam/sample.filtered.sorted.bam

qc() {
    local bam=$1 etapa=$2
    samtools flagstat "$bam" > "qc_bam/flagstat_${etapa}.txt"
    samtools stats "$bam" > "qc_bam/stats_${etapa}.txt"
    samtools coverage "$bam" > "qc_bam/coverage_${etapa}.txt"
    samtools depth -aa "$bam" > "qc_bam/depth_${etapa}.txt"
    samtools view "$bam" | awk '{print $5}' | sort -n | uniq -c > "qc_bam/mapq_${etapa}.txt"
    {
        printf 'MAPQ >=30\t'; samtools view -c -q 30 "$bam"
        printf 'Secondary\t'; samtools view -c -f 256 "$bam"
        printf 'Supplementary\t'; samtools view -c -f 2048 "$bam"
        printf 'Registros\t'; samtools view -c "$bam"
    } > "qc_bam/conteos_${etapa}.tsv"
}
qc bam/sample.sorted.bam before
qc bam/sample.filtered.sorted.bam after
python "$src/scripts/resumir.py"
cat resultados/comparacion.tsv
