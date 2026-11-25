#!/usr/bin/env bash
# Ejercicio de BLAST de rbcL en tres cloroplastos vegetales.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
input=${1:-"$src/../.evidencias/tarea-09/fuentes-ena"}
out=${2:-"$src/../.evidencias/tarea-09/bash"}
input=$(cd "$input" && pwd)
mkdir -p "$out"
cd "$out"
mkdir -p fasta blast db
export LC_ALL=C
set -x
seqkit version
blastn -version
printf 'id\tinicio\tfin\thebra\n' > genes.tsv
: > combined.fasta
tail -n +2 "$src/cloroplastos.tsv" | while IFS=$'\t' read -r acc organism length; do
    fasta="$input/$acc.fasta"
    [[ $(grep -c '^>' "$fasta") -eq 1 ]]
    sed -n '1p' "$fasta" | grep -F "$acc"
    [[ $(awk '!/^>/{n+=length($0)} END{print n}' "$fasta") -eq $length ]]
    if [[ -s $input/$acc.embl ]]; then
        feature=$(awk '
        /^FT   CDS / {location=$3}
        /^FT   [^ ]/ && !/^FT   CDS / {location=""}
        /\/gene="rbcL"/ && location!="" {print location; n++}
        END {if(n!=1) exit 1}
    ' "$input/$acc.embl")
    else
        # INSDSeq de EDirect. Se limita a una CDS rbcL de coordenadas simples.
        feature=$(xtract -input "$input/$acc.xml" -pattern INSDFeature \
                    -if INSDFeature_key -equals CDS -LOC INSDFeature_location -block INSDQualifier \
                    -if INSDQualifier_name -equals gene -and INSDQualifier_value -equals rbcL \
                    -element "&LOC")
    fi
    strand=+
    if [[ $feature =~ ^complement\((.*)\)$ ]]; then
        strand=-
        feature=${BASH_REMATCH[1]}
    fi
    [[ $feature =~ ^([0-9]+)\.\.([0-9]+)$ ]]
    start=${BASH_REMATCH[1]}
    end=${BASH_REMATCH[2]}
    printf '%s\t%d\t%d\t%s\n' "$acc" "$start" "$end" "$strand" >> genes.tsv
    seqkit subseq -r "$start:$end" "$fasta" > "fasta/$acc.tmp"
    if [[ $strand == - ]]; then
        seqkit seq --seq-type dna --reverse --complement "fasta/$acc.tmp" > "fasta/$acc.orientado"
    else
        cp "fasta/$acc.tmp" "fasta/$acc.orientado"
    fi
    awk -v id="$acc" '/^>/{$0=">" id} {print}' "fasta/$acc.orientado" > "fasta/$acc.fasta"
    cat "fasta/$acc.fasta" >> combined.fasta
done
seqkit stats -T combined.fasta > resumen_fasta.tsv
seqkit fx2tab -n -l combined.fasta > longitudes.tsv
makeblastdb -in combined.fasta -dbtype nucl -out db/cloroplastos
columns='qseqid sseqid pident length qstart qend sstart send evalue bitscore qlen slen'
: > blast/juntos.tsv
while IFS=$'\t' read -r acc _; do
    [[ $acc == Accession ]] && continue
    blastn -task blastn -query "fasta/$acc.fasta" -db db/cloroplastos -evalue 1e-20 \
        -max_hsps 1 -outfmt "6 $columns" -out "blast/$acc.tsv"
    cat "blast/$acc.tsv" >> blast/juntos.tsv
done < "$src/cloroplastos.tsv"
{
    printf 'query\tsubject\tidentidad_pct\tlongitud_HSP\tcobertura_query_pct\tclase\n'
    awk -F'\t' -v OFS='\t' '$1!=$2 {
        d=$6-$5; if(d<0)d=-d
        printf "%s\t%s\t%s\t%s\t%.2f\t%s\n",$1,$2,$3,$4,100*(1+d)/$11,($3>=95?"alta":"menor")
    }' blast/juntos.tsv | sort
} > similitudes.tsv
{
    printf 'query\tsubject\tq_inicio_genoma\tq_fin_genoma\ts_inicio_genoma\ts_fin_genoma\tgen\n'
    awk -F'\t' -v OFS='\t' 'NR==FNR {if(FNR>1){s[$1]=$2;e[$1]=$3;d[$1]=$4};next}
        function pos(id,b){return d[id]=="+"? s[id]+b-1 : e[id]-b+1}
        $1!=$2 {print $1,$2,pos($1,$5),pos($1,$6),pos($2,$7),pos($2,$8),"rbcL"}' \
        genes.tsv blast/juntos.tsv | sort
} > mapeo.tsv
cut -f6 similitudes.tsv | sed '1d' | sort | uniq -c > resumen_clases.txt
test "$(wc -l < similitudes.tsv)" -eq 7
cat genes.tsv similitudes.tsv mapeo.tsv
