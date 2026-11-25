#!/usr/bin/env bash
# Uso: bash scripts/registrar_ejecucion.sh RUTA_LOG COMANDO [ARGUMENTOS...]
set -euo pipefail
if (( $# < 2 )); then
    printf 'Uso: %s RUTA_LOG COMANDO [ARGUMENTOS...]\n' "$0" >&2
    exit 2
fi
log=$1
shift
mkdir -p "$(dirname "$log")"
(
    printf 'Inicio: %s\nDirectorio: %s\nComando:' "$(date -Is)" "$PWD"
    printf ' %q' "$@"
    printf '\n'
    if "$@"; then codigo=0; else codigo=$?; fi
    printf '\nFin: %s\nexit_code=%d\n' "$(date -Is)" "$codigo"
    exit "$codigo"
) 2>&1 | tee "$log"
