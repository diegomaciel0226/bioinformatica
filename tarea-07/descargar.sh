#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
out=${1:-"$src/../.evidencias/tarea-07/fuentes"}
mkdir -p "$out"
cd "$out"
df -h .
free -h
nproc
while IFS=$'\t' read -r archivo limite url; do
    [[ $archivo == archivo ]] && continue
    if [[ ! -s $archivo ]]; then
        printf 'Fuente %s\n' "$url"
        curl -fsSL -I --connect-timeout 20 --max-time 45 "$url" > "$archivo.head"
        bytes=$(awk 'tolower($1)=="content-length:" {gsub(/\r/,"",$2); n=$2} END{print n}' "$archivo.head")
        if [[ ! $bytes =~ ^[0-9]+$ ]] || (( bytes > limite )); then
            printf 'Tamaño indeterminado o mayor al límite para %s\n' "$archivo" >&2
            exit 2
        fi
        curl -fsSL --connect-timeout 20 --max-time 3600 --max-filesize "$limite" \
             -w '%{http_code} %{size_download}\n' -o "$archivo.parcial" "$url"
        test "$(stat -c %s "$archivo.parcial")" -eq "$bytes"
        mv "$archivo.parcial" "$archivo"
    fi
    sha256sum "$archivo"
done < "$src/fuentes.tsv"
bgzip -@ 4 -t chr20.vcf.gz
gzip -t chr20.fa.gz chr20.115.gff3.gz clinvar.vcf.gz
