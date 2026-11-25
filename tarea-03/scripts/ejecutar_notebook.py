"""Ejecuta las celdas reales con Jupyter y guarda otra copia con sus salidas."""
import argparse
from pathlib import Path

import nbformat
from nbclient import NotebookClient

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("notebook", type=Path)
parser.add_argument("directorio", type=Path)
parser.add_argument("salida", type=Path)
args = parser.parse_args()
notebook = nbformat.read(args.notebook, as_version=4)
NotebookClient(notebook, timeout=90, resources={
    "metadata": {"path": str(args.directorio.resolve())}
}).execute()
nbformat.validate(notebook)
nbformat.write(notebook, args.salida)
print("Celdas de código ejecutadas:", sum(
    cell.cell_type == "code" and cell.execution_count is not None for cell in notebook.cells))
