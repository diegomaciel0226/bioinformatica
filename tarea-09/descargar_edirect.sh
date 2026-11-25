#!/usr/bin/env bash
# Opción de recuperación exclusivamente para las tres accesiones vegetales.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
out=${1:-"$src/../.evidencias/tarea-09/fuentes-edirect"}
if [[ ! ${NCBI_EMAIL:-} =~ ^[^[:space:]@]+@[^[:space:]@]+\.[^[:space:]@]+$ ||
      ${NCBI_EMAIL:-} =~ @(example\.|ejemplo\.) ]]; then
    printf 'Define NCBI_EMAIL con tu correo de contacto real.\n' >&2
    exit 1
fi
export EMAIL="$NCBI_EMAIL"
mkdir -p "$out"
while IFS=$'\t' read -r acc organism length; do
    [[ $acc == Accession ]] && continue
    printf 'ESearch y EFetch %s (%s)\n' "$acc" "$organism"
    esearch -db nuccore -query "$acc[Accession] AND chloroplast[Title]" |
        efetch -format fasta > "$out/$acc.fasta"
    sleep 1
    efetch -db nuccore -id "$acc" -format gbc > "$out/$acc.xml"
    # Cotejar accesión y longitud con el manifiesto antes de usar la anotación.
    record=$(xtract -input "$out/$acc.xml" -pattern INSDSeq -element INSDSeq_accession-version INSDSeq_length)
    [[ $record == "$acc"$'\t'"$length" ]]
    awk -v id="$acc" 'NR==1 { exit ($1 != ">" id) }' "$out/$acc.fasta"
    sleep 1
done < "$src/cloroplastos.tsv"
