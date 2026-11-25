#!/usr/bin/env bash
# Anotación local con los modelos de Ensembl 115 de chr20.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
fuentes=${1:-"$src/../.evidencias/tarea-07/fuentes"}
fuentes=$(cd "$fuentes" && pwd)
out=${2:-"$src/../.evidencias/tarea-07/proyecto"}
mkdir -p "$out"
cd "$out"
set -x
mkdir -p referencia/snpeff/chr20_115 anotaciones resultados
export MPLCONFIGDIR="$PWD/.matplotlib"
fasta=$(realpath referencia/chr20.fa)
gff="$PWD/referencia/chr20.115.sorted.gff3.gz"
data="$PWD/referencia/snpeff"
config="$data/snpEff.config"
gzip -cd "$fuentes/chr20.115.gff3.gz" > "$data/chr20_115/genes.gff"
ln -sfn "$fasta" "$data/chr20_115/sequences.fa"
printf 'data.dir = %s\nchr20_115.genome : Homo sapiens GRCh38 chr20 Ensembl 115\n' "$data" > "$config"
snpEff -version
snpEff build -c "$config" -dataDir "$data" -gff3 -noCheckCds -noCheckProtein chr20_115 > resultados/snpeff-build.log 2>&1
snpEff ann -Xmx2g -noStats -noDownload -c "$config" -dataDir "$data" chr20_115 datos/candidatas_5000.vcf.gz |
    bcftools view -Oz -o anotaciones/chr20_snpeff.vcf.gz
bcftools index -f anotaciones/chr20_snpeff.vcf.gz
bcftools query -f '%CHROM\t%POS\t%REF\t%ALT\t%INFO/ANN\n' anotaciones/chr20_snpeff.vcf.gz > anotaciones/anotaciones_snpeff.tsv

# Tabix requiere orden por posición. El GFF de Ensembl agrupa genes por transcrito.
{ awk '/^#/ && !/^###/' "$data/chr20_115/genes.gff"; awk '!/^#/' "$data/chr20_115/genes.gff" |
    LC_ALL=C sort -k1,1 -k4,4n -s; } | bgzip -c > "$gff"
tabix -f -p gff "$gff"
vep --help > resultados/vep-version.txt
vep --species homo_sapiens --assembly GRCh38 --gff "$gff" --fasta "$fasta" \
    --input_file datos/candidatas_5000.vcf.gz --format vcf --vcf --no_stats \
    --output_file anotaciones/chr20_vep.vcf --force_overwrite --symbol --canonical --allele_number \
    --fields Allele,Consequence,IMPACT,SYMBOL,Gene,Feature,BIOTYPE,CANONICAL,ALLELE_NUM
bcftools query -f '%CHROM\t%POS\t%REF\t%ALT\t%INFO/CSQ\n' anotaciones/chr20_vep.vcf > anotaciones/anotaciones_vep.tsv
# Comprobar que ambas herramientas devolvieron exactamente los alelos de entrada.
key='%CHROM\t%POS\t%REF\t%ALT\n'
for annotation in anotaciones/chr20_snpeff.vcf.gz anotaciones/chr20_vep.vcf; do
    diff <(bcftools query -f "$key" datos/candidatas_5000.vcf.gz | sort) \
         <(bcftools query -f "$key" "$annotation" | sort)
done
python "$src/scripts/integrar_anotaciones.py" anotaciones
