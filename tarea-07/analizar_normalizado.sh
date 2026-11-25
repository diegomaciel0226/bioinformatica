#!/usr/bin/env bash
# Repite las etapas de filtrado, frecuencia y ClinVar tras la normalización.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
fuentes=${1:-"$src/../.evidencias/tarea-07/fuentes"}
fuentes=$(cd "$fuentes" && pwd)
out=${2:-"$src/../.evidencias/tarea-07/proyecto"}
cd "$out"
export LC_ALL=C
export MPLCONFIGDIR="$PWD/.matplotlib"
set -x
ref=referencia/chr20.fa
clinvar="$fuentes/clinvar.vcf.gz"
read -r contig length _ < "$ref.fai"
[[ $contig == 20 && $length == 64444167 ]]
region="$((length / 4 + 1))-$((length * 3 / 4))"
indexar() { bcftools index -f "$1"; }
detectar_contig() {
    bcftools index -s "$1" | awk '$1=="20" || $1=="chr20" {print $1}'
}
armonizar() {
    if [[ $1 == chr20 ]]; then
        bcftools annotate --rename-chrs datos/mapa_contigs.tsv -Ou "$2"
    else
        bcftools view -Ou "$2"
    fi
}
norm=datos/chr20_normalizado.bcf
test -s "$norm.csi"
# PASS conserva los filtros aplicados por el proyecto de origen.
bcftools view -f PASS -Ob -o datos/chr20_pass.bcf "$norm"
pass=datos/chr20_pass.bcf
indexar "$pass"
bcftools query -f '%FILTER\t%QUAL\n' "$norm" |
    awk -F '\t' 'BEGIN{OFS="\t"; print "FILTER","registros","QUAL_presente"}
        {n[$1]++; q[$1]+=($2!=".")} END{for(f in n) print f,n[f],q[f]}' > resultados/distribucion_filtros.tsv
base=$pass
politica=PASS
if [[ $(bcftools index -n "$pass") == 0 ]]; then
    # Esta liberación puede carecer de FILTER asignado. Mantener el PASS literal
    # vacío y usar el conjunto de sitios sin filtro asignado para continuar.
    base=datos/chr20_sin_filtro_asignado.bcf
    politica=sin_filtro_asignado
    bcftools view -f . -Ob -o "$base" "$norm"
    indexar "$base"
    test "$(bcftools index -n "$base")" -gt 0
fi
printf 'politica\tregistros\n%s\t%s\n' "$politica" "$(bcftools index -n "$base")" > resultados/politica_filtros.tsv
bcftools stats "$base" > resultados/estadisticas_chr20.txt
bcftools annotate -x INFO/AC,INFO/AN,INFO/AF -Ou "$base" |
    bcftools +fill-tags - -Ou -- -t AC,AN,AF |
    bcftools view -G -Oz -o datos/chr20_con_af.vcf.gz
af=datos/chr20_con_af.vcf.gz
indexar "$af"
bcftools view -i 'QUAL!="." && QUAL>=30' -Oz -o datos/chr20_qual30.vcf.gz "$af"
for type in snps indels; do
    bcftools view -v "$type" -Oz -o "datos/chr20_$type.vcf.gz" "$af"
    indexar "datos/chr20_$type.vcf.gz"
done
indexar datos/chr20_qual30.vcf.gz
sed -n '1p' resultados/muestras_1000g.txt > datos/muestra_ejemplo.txt
bcftools view -S datos/muestra_ejemplo.txt -Oz -o datos/chr20_una_muestra.vcf.gz "$base"
for gt in het AA; do
    bcftools view -i "GT=\"$gt\"" -Oz -o "datos/chr20_gt_$gt.vcf.gz" datos/chr20_una_muestra.vcf.gz
    indexar "datos/chr20_gt_$gt.vcf.gz"
done

bcftools query -f '%CHROM\t%POS\t%REF\t%ALT\t%INFO/AC\t%INFO/AN\t%INFO/AF\n' "$af" > resultados/frecuencias_chr20.tsv
bcftools view -i 'INFO/AF!="." && INFO/AF<0.01' -Oz -o datos/chr20_raras.vcf.gz "$af"
indexar datos/chr20_raras.vcf.gz
# sed consume el archivo completo para no generar SIGPIPE bajo pipefail.
bcftools view datos/chr20_raras.vcf.gz | awk '/^#/ {print; next} ++records<=5000' | bgzip -c > datos/candidatas_5000.vcf.gz
indexar datos/candidatas_5000.vcf.gz
bcftools query -f '%CHROM\t%POS\t%REF\t%ALT\t%QUAL\t%FILTER\t%INFO/AF\n' datos/candidatas_5000.vcf.gz > anotaciones/variantes_base.tsv

clin=$(detectar_contig "$clinvar")
[[ $clin == 20 || $clin == chr20 ]]
bcftools view -r "$clin:$region" -Ou "$clinvar" |
    armonizar "$clin" - |
    bcftools norm -f "$ref" -c e -m -any -Ou - |
    bcftools view -v snps,indels -t "20:$region" -Ou - |
    bcftools sort -T "$PWD/datos" -Oz -o datos/clinvar_normalizado.vcf.gz
indexar datos/clinvar_normalizado.vcf.gz
bcftools isec -c none -n=2 -p resultados/coincidencias_clinvar "$af" datos/clinvar_normalizado.vcf.gz
bcftools query -f '%CHROM\t%POS\t%REF\t%ALT\t%INFO/CLNSIG\t%INFO/CLNREVSTAT\t%ID\n' \
    datos/clinvar_normalizado.vcf.gz > anotaciones/clinvar_exportado.tsv

{
    printf 'archivo\tregistros\n'
    for f in datos/{chr20_mitad.vcf.gz,chr20_mitad.bcf,chr20_recuperado.vcf.gz,chr20_normalizado.bcf,chr20_pass.bcf,chr20_con_af.vcf.gz,chr20_qual30.vcf.gz,chr20_snps.vcf.gz,chr20_indels.vcf.gz,chr20_gt_het.vcf.gz,chr20_gt_AA.vcf.gz,chr20_raras.vcf.gz,candidatas_5000.vcf.gz,clinvar_normalizado.vcf.gz}; do
        printf '%s\t%s\n' "$f" "$(bcftools index -n "$f")"
    done
} > resultados/conteos.tsv
python "$src/scripts/graficar_frecuencias.py" resultados/frecuencias_chr20.tsv resultados/histograma_af.png > resultados/resumen_af.txt
python "$src/scripts/integrar_anotaciones.py" anotaciones
cat resultados/origen.tsv resultados/politica_filtros.tsv resultados/distribucion_filtros.tsv resultados/conteos.tsv resultados/resumen_af.txt resultados/vqsr_campos.tsv
