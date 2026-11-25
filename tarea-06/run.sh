#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
salida=${1:-"$src/../.evidencias/tarea-06/proyecto"}
mkdir -p "$salida"
cd "$salida"
mkdir -p referencia haplotipos fastq sam bam truth bed resultados qc comparacion
export LC_ALL=C
set -x
python --version
{ art_illumina --help || true; } | sed -n '1,12p'
{ bwa || true; } 2>&1 | sed -n '1,5p'
samtools --version | sed -n '1,2p'
bcftools --version
bedtools --version
python "$src/scripts/generar_dataset.py"
art_illumina -ss HS25 -i haplotipos/hap1.fa -p -l 150 -f 10 -m 350 -s 50 -rs 101 -o fastq/hap1_
art_illumina -ss HS25 -i haplotipos/hap2.fa -p -l 150 -f 10 -m 350 -s 50 -rs 202 -o fastq/hap2_
for mate in 1 2; do
    cat "fastq/hap1_${mate}.fq" "fastq/hap2_${mate}.fq" > "fastq/sample_R${mate}.fastq"
done
ref=referencia/reference.fa
bwa index "$ref"
samtools faidx "$ref"
bwa mem -t 4 -R '@RG\tID:simulacion\tSM:SAMPLE' "$ref" fastq/sample_R{1,2}.fastq > sam/sample.sam
samtools view -b -o bam/sample.bam sam/sample.sam
samtools sort -o bam/sample.sorted.bam bam/sample.bam
bam=bam/sample.sorted.bam
samtools index "$bam"
samtools quickcheck "$bam"
samtools flagstat "$bam" > qc/flagstat.txt
pileup=(-f "$ref" -a FORMAT/DP,FORMAT/AD,FORMAT/ADF,FORMAT/ADR -Ou "$bam")
bcftools mpileup "${pileup[@]}" > resultados/sample.bcf
bcftools call -mv -Ov -o resultados/raw.vcf resultados/sample.bcf
bcftools mpileup "${pileup[@]}" | bcftools call -mv -Ov -o resultados/raw_pipe.vcf
diff <(bcftools view -H resultados/raw.vcf) <(bcftools view -H resultados/raw_pipe.vcf)

raw=resultados/raw.vcf.gz
bgzip -c resultados/raw.vcf > "$raw"
bcftools index -f "$raw"
bcftools view -h "$raw" > qc/cabecera.vcf
bcftools view -r chr1:100000-200000 -Oz -o resultados/region.vcf.gz "$raw"
for type in snps indels; do
    bcftools view -v "$type" -Oz -o "resultados/${type}.vcf.gz" "$raw"
done
bcftools view -i 'QUAL>=30 && FMT/DP[0]>=10' -Oz -o resultados/qual30_dp10.vcf.gz "$raw"
bcftools view -e 'QUAL<30' -Oz -o resultados/excluir_qual_baja.vcf.gz "$raw"
fmt='%CHROM\t%POS\t%REF\t%ALT\t%QUAL[\t%GT\t%DP\t%AD\t%ADF\t%ADR]\n'
{ printf 'CHROM\tPOS\tREF\tALT\tQUAL\tGT\tDP\tAD\tADF\tADR\n'; bcftools query -f "$fmt" "$raw"; } > resultados/evidencia_alelica.tsv
bcftools query -i 'GT="het"' -f "$fmt" "$raw" > resultados/heterocigotas.tsv

bcftools norm -m -any -Oz -o resultados/split.vcf.gz "$raw"
bcftools norm -f "$ref" -c e -m -any -Oz -o resultados/normalized.vcf.gz "$raw"
norm=resultados/normalized.sorted.vcf.gz
bcftools sort resultados/normalized.vcf.gz -Oz -o "$norm"
bcftools index -f "$norm"
bgzip -c truth/truth_variants.vcf > truth/truth_variants.vcf.gz
bcftools norm -f "$ref" -c e -m -any -Ou truth/truth_variants.vcf.gz | bcftools sort -Oz -o truth/truth.norm.vcf.gz
bcftools index -f truth/truth.norm.vcf.gz
bcftools isec -c none -p comparacion/isec truth/truth.norm.vcf.gz "$norm"
bcftools stats "$raw" > qc/stats_raw.txt
bcftools stats "$norm" > qc/stats_normalized.txt
for context in exons genes targets repeats; do
    bedtools intersect -a "$norm" -b "bed/${context}.bed" -u -header > "resultados/variants_${context}.vcf"
done
bedtools intersect -a "$norm" -b bed/repeats.bed -v -header > resultados/non_repeat_variants.vcf
bcftools query -f '%CHROM\t%POS0\t%END\t%REF\t%ALT\n' "$norm" > resultados/variants.bed
sort -k1,1 -k2,2n resultados/variants.bed > resultados/variants.sorted.bed
sort -k1,1 -k2,2n bed/genes.bed > bed/genes.sorted.bed
bedtools closest -a resultados/variants.sorted.bed -b bed/genes.sorted.bed -d > resultados/closest_gene.tsv
bedtools coverage -a bed/targets.bed -b "$bam" > qc/target_coverage.tsv

# Anotación por coincidencia exacta de alelo; la tabla está ordenada como el VCF.
bcftools query -f '%CHROM\t%POS\t%REF\t%ALT\tEXON\n' resultados/variants_exons.vcf | bgzip -c > resultados/contexto.tsv.gz
tabix -f -s 1 -b 2 -e 2 resultados/contexto.tsv.gz
printf '##INFO=<ID=CONTEXTO,Number=1,Type=String,Description="Solapamiento con exón sintético">\n' > resultados/contexto.hdr
bcftools annotate -a resultados/contexto.tsv.gz -h resultados/contexto.hdr -c CHROM,POS,REF,ALT,INFO/CONTEXTO -Oz -o resultados/anotado.vcf.gz "$norm"
bcftools view --regions-overlap pos -r chr1:1-250000 -Oz -o resultados/parte1.vcf.gz "$norm"
bcftools view --regions-overlap pos -r chr1:250001-500000 -Oz -o resultados/parte2.vcf.gz "$norm"
bcftools index -f resultados/parte1.vcf.gz
bcftools index -f resultados/parte2.vcf.gz
bcftools concat -Oz -o resultados/reunido.vcf.gz resultados/parte{1,2}.vcf.gz
diff <(bcftools view -H "$norm") <(bcftools view -H resultados/reunido.vcf.gz)
python "$src/scripts/resumir.py"
cat comparacion/metricas.tsv comparacion/contexto.tsv
