"""Construye el notebook autocontenido, con versiones sucesivas del script."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = "datos/StudentsPerformance.csv"
URL = "https://www.kaggle.com/api/v1/datasets/download/spscientist/students-performance-in-exams"
CSV_SHA256 = "ade5869dba8b2d3e2b96379359fb2f61cb0308e8394d9b1ba37e174cfe3bee69"
HEADER = """#!/usr/bin/env bash
set -euo pipefail
"""
ARGUMENTO = """if (( $# != 1 )); then
    echo 'Error: debes proporcionar un archivo CSV.' >&2
    exit 1
fi
ARCHIVO=$1
"""
VALIDAR = """if [[ ! -f "$ARCHIVO" ]]; then
    echo 'Error: el archivo no existe.' >&2
    exit 2
fi
"""
BUSQUEDA = """if (( $# < 1 || $# > 2 )); then
    echo 'Error: número de argumentos inválido.' >&2
    exit 1
fi
ARCHIVO=$1
""" + VALIDAR + """
if (( $# == 2 )); then
    grep -F -- "$2" < "$ARCHIVO" || [[ $? == 1 ]]
    n=$(grep -cF -- "$2" < "$ARCHIVO" || [[ $? == 1 ]])
    printf 'Coincidencias: %s\\n' "$n"
else
    echo "Analizando: $ARCHIVO"
fi
"""
MULTIPLE = """if (( $# < 2 )); then
    echo 'Error: indica el CSV y al menos un término.' >&2
    exit 1
fi
ARCHIVO=$1
""" + VALIDAR + """
shift
for termino in "$@"; do
    n=$(grep -cF -- "$termino" < "$ARCHIVO" || [[ $? == 1 ]])
    printf 'Termino: %s\\nCoincidencias: %s\\n' "$termino" "$n"
done
"""


def crear():
    cells = []

    def markdown(source):
        cells.append({"cell_type": "markdown", "metadata": {}, "source": source})

    def bash(source, project=True):
        prefix = "%%bash\nset -e\n"
        if project:
            prefix += "cd proyecto_shell\n"
        cells.append({"cell_type": "code", "metadata": {}, "source": prefix + source,
                      "outputs": [], "execution_count": None})

    def script(content):
        bash("cat > analizar_estudiantes.sh <<'SCRIPT'\n" + content
             + "\nSCRIPT\nchmod +x analizar_estudiantes.sh\ncat analizar_estudiantes.sh")

    markdown("# Tarea 3. Rendimiento académico con Shell\n\n"
             "La primera celda prepara y verifica el CSV publicado por spscientist en Kaggle.\n\n"
             "Si la descarga falla en Google Colab, descarga el ZIP desde la "
             "[ficha de Kaggle](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams). "
             "Extrae `StudentsPerformance.csv` y súbelo sin renombrar al directorio `/content` "
             "desde el panel **Archivos** de Colab. Vuelve a ejecutar todas las celdas. "
             "La primera celda acepta ese archivo o uno ya situado en `proyecto_shell/datos/`.")
    bash(f"""mkdir -p proyecto_shell/datos
csv='proyecto_shell/{DATA}'
entrada=$csv
if [[ ! -e "$csv" ]]; then
    if [[ -f StudentsPerformance.csv ]]; then
        entrada=StudentsPerformance.csv
    else
        temporal=$(mktemp -d)
        trap 'rm -f -- "$temporal/kaggle.zip" "$temporal/StudentsPerformance.csv"; rmdir -- "$temporal"' EXIT
        entrada="$temporal/StudentsPerformance.csv"
        if ! curl -fsSL --retry 2 --max-time 60 --max-filesize 1500000 '{URL}' -o "$temporal/kaggle.zip" ||
           ! unzip -p "$temporal/kaggle.zip" StudentsPerformance.csv > "$entrada"; then
            printf '%s\\n' 'Descarga fallida. Sube StudentsPerformance.csv como indica la celda anterior.' >&2
            exit 1
        fi
    fi
fi
if ! printf '%s  %s\\n' '{CSV_SHA256}' "$entrada" | sha256sum --check --status; then
    printf '%s\\n' 'El CSV no coincide con la versión oficial verificada. Usa el archivo extraído del ZIP de Kaggle.' >&2
    exit 1
fi
if [[ "$entrada" != "$csv" ]]; then
    cp -- "$entrada" "$csv"
fi
sha256sum "$csv"
""", project=False)
    markdown("## 3.1 Exploración inicial")
    bash(f"""head -n 10 {DATA}
tail -n 10 {DATA}
wc -l {DATA}
awk -F, 'NR==1 {{print NF; exit}}' {DATA}
awk -F, 'NR==1 {{sub(/\\r$/, "", $NF); for(i=1;i<=NF;i++) {{gsub(/"/,"",$i); print i ": " $i}}; exit}}' {DATA}""")
    markdown("## 3.2 Manejo de un argumento")
    script(HEADER + ARGUMENTO + 'echo "Analizando: $ARCHIVO"')
    bash(f"""./analizar_estudiantes.sh {DATA}
./analizar_estudiantes.sh || test "$?" -eq 1""")
    markdown("## 3.3 Validación del archivo")
    script(HEADER + ARGUMENTO + VALIDAR + 'echo "Analizando: $ARCHIVO"')
    bash("""set +e
./analizar_estudiantes.sh datos/no_existe.csv
codigo=$?
echo "$codigo"
test "$codigo" -eq 2""")
    final = (ROOT / "analizar_estudiantes.sh").read_text()
    fn = final[final.index("estadisticas()"): final.index("\ncoincidencias()")]
    markdown("## 3.4 Estadísticas generales")
    bash(fn + f"\nARCHIVO={DATA}\nestadisticas general")
    markdown("## 3.5 Alto rendimiento")
    bash(fn + f"\nARCHIVO={DATA}\nestadisticas alto")
    markdown("## 3.6 Género")
    bash(fn + f"\nARCHIVO={DATA}\nestadisticas genero")
    markdown("## 3.7 Preparación para el examen")
    bash(fn + f"\nARCHIVO={DATA}\nestadisticas curso")
    markdown("El grupo que completó el curso obtuvo un promedio mayor en matemáticas, "
             "lectura y escritura en el CSV analizado.")
    markdown("## 3.8 Búsqueda y expresiones regulares")
    bash(f"grep completed {DATA}")
    bash(f"grep -c completed {DATA}")
    bash(f"grep -E 'group A|group B' {DATA}")
    markdown("## 3.9 Tuberías")
    bash(f"""grep completed {DATA} | wc -l
grep 'group A' {DATA} | wc -l
awk -F, 'NR>1 {{gsub(/"/, "", $6); print $6+0}}' {DATA} | sort -n""")
    markdown("## 3.10 Segundo argumento")
    script(HEADER + BUSQUEDA)
    bash(f"./analizar_estudiantes.sh {DATA} completed")
    markdown("## 3.11 Múltiples términos\n"
             "`grep` busca subcadenas de forma literal. Si se necesita una categoría exacta, "
             "se puede buscar con sus comillas CSV.")
    script(HEADER + MULTIPLE)
    bash(f"./analizar_estudiantes.sh {DATA} female completed standard")
    markdown("## 3.12 Menú interactivo")
    script(final)
    bash(f"""printf '0\\n1\\n2\\n3\\n4\\n5\\ncompleted\\n6\\n7\\n' | ./analizar_estudiantes.sh {DATA}""")
    markdown("## 3.13 Redirecciones")
    bash(f"""printf '6\\n7\\n' | ./analizar_estudiantes.sh {DATA}
./analizar_estudiantes.sh datos/no_existe.csv 2> resultados/errores.log || test "$?" -eq 2""")
    bash("cat resultados/reporte.txt")
    bash("cat resultados/errores.log")
    bash("""echo 'FIN DEL REPORTE' >> resultados/reporte.txt
tail -n 1 resultados/reporte.txt""")
    markdown("## 3.14 Ejecución condicional")
    bash(f"""test -f {DATA} && echo 'Archivo encontrado.'
test -f datos/no_existe.csv || echo 'Archivo no encontrado.'""")
    markdown("## 3.15 Reporte automático final")
    bash(f"""printf '6\\n7\\n' | ./analizar_estudiantes.sh {DATA}
cat resultados/reporte.txt""")
    for i, cell in enumerate(cells, 1):
        cell["id"] = f"celda-{i:02d}"
    return {"cells": cells, "metadata": {"kernelspec": {
        "display_name": "Python 3", "language": "python", "name": "python3"}},
        "nbformat": 4, "nbformat_minor": 5}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "Tarea_03_Shell.ipynb")
    args = parser.parse_args()
    args.output.write_text(json.dumps(crear(), indent=1, ensure_ascii=False) + "\n")
