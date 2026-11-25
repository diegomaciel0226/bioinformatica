#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C

if (( $# == 0 )); then
    echo 'Error: número de argumentos inválido.' >&2
    exit 1
fi
ARCHIVO=$1
shift
if [[ ! -f "$ARCHIVO" ]]; then
    echo 'Error: el archivo no existe.' >&2
    exit 2
fi
echo "Analizando: $ARCHIVO"

# && ejecuta el siguiente comando si el anterior termina correctamente.
# || ejecuta el siguiente comando si el anterior falla.
# Este CSV tiene campos entre comillas sin comas internas.
estadisticas() {
    awk -F, -v modo="$1" '
    function grupos(campo, etiqueta) {
        printf "%s - estudiantes: %d\n", etiqueta, n[campo]
        printf "%s - matemáticas: %s\n", etiqueta, media(m[campo], n[campo])
        printf "%s - lectura: %s\n", etiqueta, media(r[campo], n[campo])
        printf "%s - escritura: %s\n", etiqueta, media(w[campo], n[campo])
    }
    function media(suma, cuenta) {
        return cuenta ? sprintf("%.2f", suma/cuenta) : "NA"
    }
    NR == 1 {
        if (modo=="info") {
            nc=NF
            sub(/\r$/, "", $NF)
            for (i=1; i<=NF; i++) { gsub(/"/, "", $i); encabezados[i]=$i }
        }
        next
    }
    {
        gsub(/"/, "", $0)
        mscore=$6+0; rscore=$7+0; wscore=$8+0
        total++; tm+=mscore; tr+=rscore; tw+=wscore
        if (total==1 || mscore>maximo) maximo=mscore
        if (total==1 || mscore<minimo) minimo=mscore
        if (mscore>=80) altas++
        if (mscore>=80 && rscore>=80 && wscore>=80) tres++
        genero=$1; curso=$5
        n[genero]++; m[genero]+=mscore; r[genero]+=rscore; w[genero]+=wscore
        n[curso]++; m[curso]+=mscore; r[curso]+=rscore; w[curso]+=wscore
    }
    END {
        if (modo=="info") {
            printf "Estudiantes: %d\nColumnas: %d\n", total, nc
            for (i=1; i<=nc; i++) printf "%d: %s\n", i, encabezados[i]
        }
        if (modo=="general") {
            printf "Estudiantes: %d\nPromedio matemáticas: %s\nPromedio lectura: %s\nPromedio escritura: %s\n", total, media(tm,total), media(tr,total), media(tw,total)
            printf "Máximo matemáticas: %s\nMínimo matemáticas: %s\n", total ? maximo : "NA", total ? minimo : "NA"
        }
        if (modo=="alto") printf "Matemáticas >= 80: %d\nTres materias >= 80: %d\n", altas, tres
        if (modo=="reporte") {
            print "===================================="
            print "REPORTE DE RENDIMIENTO ACADÉMICO"
            print "===================================="
            printf "Total de estudiantes: %d\n", total
            print "PROMEDIOS GENERALES"
            printf "Matemáticas: %s\nLectura: %s\nEscritura: %s\n", media(tm,total), media(tr,total), media(tw,total)
            print "MATEMÁTICAS"
            printf "Máxima: %s\nMínima: %s\nEstudiantes >= 80: %d\nTres materias >= 80: %d\n", total ? maximo : "NA", total ? minimo : "NA", altas, tres
            print "ANÁLISIS POR GÉNERO"
        }
        if (modo=="genero" || modo=="reporte") {
            grupos("female", "Female"); grupos("male", "Male")
        }
        if (modo=="reporte") print "PREPARACIÓN PARA EL EXAMEN"
        if (modo=="curso" || modo=="reporte") {
            grupos("completed", "Completed"); grupos("none", "None")
        }
        if (modo=="reporte") print "===================================="
    }' < "$ARCHIVO"
}

coincidencias() {
    local estado
    grep -cF -- "$1" < "$ARCHIVO" || {
        estado=$?
        if (( estado != 1 )); then return "$estado"; fi
    }
}
buscar() {
    local estado
    grep -F -- "$1" < "$ARCHIVO" || {
        estado=$?
        if (( estado != 1 )); then return "$estado"; fi
    }
    printf 'Coincidencias: %s\n' "$(coincidencias "$1")"
}

if (( $# )); then
    for termino in "$@"; do
        printf 'Termino: %s\nCoincidencias: %s\n' "$termino" "$(coincidencias "$termino")"
    done
    exit 0
fi

mkdir -p resultados
while true; do
    cat <<'MENU'
ANÁLISIS DE RENDIMIENTO ACADÉMICO
1) Mostrar información general
2) Calcular estadísticas
3) Analizar por género
4) Analizar preparación para examen
5) Buscar registros
6) Generar reporte
7) Salir
MENU
    IFS= read -r opcion || exit 0
    case "$opcion" in
        1) estadisticas info ;;
        2) estadisticas general ;;
        3) estadisticas genero ;;
        4) estadisticas curso ;;
        5) echo 'Término de búsqueda:'; IFS= read -r termino || exit 0; buscar "$termino" ;;
        6) estadisticas reporte > resultados/reporte.txt; echo 'Reporte generado en resultados/reporte.txt' ;;
        7) exit 0 ;;
        *) echo 'Opción inválida.' >&2 ;;
    esac
done
