#!/usr/bin/env bash
set -euo pipefail
: "${1:?Indica el nombre de muestra}"
printf 'Muestra: %s\nR1: datos/%s_R1.fastq\nR2: datos/%s_R2.fastq\n' "$1" "$1" "$1"
