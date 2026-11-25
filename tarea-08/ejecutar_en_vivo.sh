#!/usr/bin/env bash
set +x
set -euo pipefail

repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$repo"
if [[ -z ${NCBI_EMAIL:-} ]]; then
    if [[ ! -t 0 ]]; then
        printf 'NCBI_EMAIL no está disponible. Ejecuta este script en tu terminal WSL.\n' >&2
        exit 2
    fi
    IFS= read -rs -p 'Ingresa tu correo de contacto NCBI y pulsa Enter. ' NCBI_EMAIL
    printf '\n'
fi
export NCBI_EMAIL

evidence="$repo/.evidencias/tarea-08"
mkdir -p -- "$evidence"
run_dir=$(mktemp -d "$evidence/ejecucion-viva.XXXXXX")
logger="$repo/scripts/registrar_ejecucion.sh"
printf 'Evidencias en %s\n' "$run_dir"
bash "$logger" "$run_dir/ejecucion.log" python tarea-08/ncbi_eutilities.py \
    --output "$run_dir/ncbi_results"
bash "$logger" "$run_dir/validacion.log" python tarea-08/validar_resultados.py "$run_dir/ncbi_results"
