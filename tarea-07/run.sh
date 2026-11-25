#!/usr/bin/env bash
# BCFtools, SAMtools y tabix deben estar en PATH.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
fuentes=${1:-"$src/../.evidencias/tarea-07/fuentes"}
fuentes=$(cd "$fuentes" && pwd)
out=${2:-"$src/../.evidencias/tarea-07/proyecto"}
chr_vcf=${3:-chr20.vcf.gz}
mkdir -p "$out"
cd "$out"
mkdir -p datos referencia anotaciones resultados
export LC_ALL=C
export MPLCONFIGDIR="$PWD/.matplotlib"
set -x
bcftools --version
samtools --version | sed -n '1,2p'
ref=referencia/chr20.fa
vcf="$fuentes/$chr_vcf"
clinvar="$fuentes/clinvar.vcf.gz"
gzip -cd "$fuentes/chr20.fa.gz" > "$ref"
samtools faidx "$ref"
read -r contig length _ < "$ref.fai"
[[ $contig == 20 && $length == 64444167 ]]
start=$((length / 4 + 1))
end=$((length * 3 / 4))
region="$start-$end"
samtools faidx "$ref" "20:$region" > referencia/chr20_mitad.fa
samtools faidx referencia/chr20_mitad.fa

detectar_contig() {
    bcftools index -s "$1" | awk '$1=="20" || $1=="chr20" {print $1}'
}
indexar() { bcftools index -f "$1"; }
origen=$(detectar_contig "$vcf")
[[ $origen == 20 || $origen == chr20 ]]
bcftools view -h "$vcf" > resultados/cabecera_1000g.vcf
bcftools query -l "$vcf" > resultados/muestras_1000g.txt
{
    printf 'contig\tinicio\tfin\tlongitud_cromosoma\tmuestras\tregistros_fuente\n'
    printf '%s\t%d\t%d\t%d\t%d\t%s\n' "$origen" "$start" "$end" "$length" \
        "$(wc -l < resultados/muestras_1000g.txt)" "$(bcftools index -n "$vcf")"
} > resultados/origen.tsv
bcftools view --regions-overlap pos -r "$origen:$region" -Oz --threads 2 -o datos/chr20_mitad.vcf.gz "$vcf"
indexar datos/chr20_mitad.vcf.gz
bcftools view -Ob --threads 2 -o datos/chr20_mitad.bcf datos/chr20_mitad.vcf.gz
indexar datos/chr20_mitad.bcf
bcftools view -Oz --threads 2 -o datos/chr20_recuperado.vcf.gz datos/chr20_mitad.bcf
indexar datos/chr20_recuperado.vcf.gz
key='%CHROM\t%POS\t%REF\t%ALT\n'
diff <(bcftools query -f "$key" datos/chr20_mitad.vcf.gz) <(bcftools query -f "$key" datos/chr20_recuperado.vcf.gz)
diff <(bcftools query -l datos/chr20_mitad.vcf.gz) <(bcftools query -l datos/chr20_recuperado.vcf.gz)
stat -c '%n %s' datos/chr20_mitad.vcf.gz datos/chr20_mitad.bcf datos/chr20_recuperado.vcf.gz > resultados/tamanos_roundtrip.tsv

printf 'chr20\t20\n' > datos/mapa_contigs.tsv
armonizar() {
    if [[ $1 == chr20 ]]; then
        bcftools annotate --rename-chrs datos/mapa_contigs.tsv -Ou "$2"
    else
        bcftools view -Ou "$2"
    fi
}
bcftools view -h datos/chr20_mitad.vcf.gz > resultados/cabecera_regional.vcf
bcftools stats datos/chr20_mitad.vcf.gz > resultados/estadisticas_regionales.txt
bcftools query -u -f '%TYPE\t%INFO/QD\t%INFO/MQ\t%INFO/FS\t%INFO/SOR\t%INFO/MQRankSum\t%INFO/ReadPosRankSum\t%INFO/DP\n' datos/chr20_mitad.vcf.gz |
    python "$src/scripts/diagnosticar.py" resultados/cabecera_regional.vcf > resultados/vqsr_campos.tsv
armonizar "$origen" datos/chr20_mitad.bcf |
    bcftools view -v snps,indels -Ou - |
    bcftools norm -f "$ref" -c e -m -any -Ou - |
    bcftools view -v snps,indels -t "20:$region" -Ou - |
    bcftools sort -T "$PWD/datos" -m 768M -Ob -o datos/chr20_normalizado.bcf
bcftools index -f datos/chr20_normalizado.bcf
bash "$src/analizar_normalizado.sh" "$fuentes" "$PWD"
