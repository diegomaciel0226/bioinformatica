"""Compone el cuadro BEFORE/AFTER a partir de archivos de SAMtools."""
from pathlib import Path

rows = {}
for stage in ("before", "after"):
    stats = {}
    for line in Path(f"qc_bam/stats_{stage}.txt").read_text().splitlines():
        if line.startswith("SN\t"):
            _, name, value, *_ = line.split("\t")
            stats[name.rstrip(":")] = value
    counts = dict(line.split("\t") for line in
                  Path(f"qc_bam/conteos_{stage}.tsv").read_text().splitlines())
    bases = total_depth = 0
    breadth = dict.fromkeys((1, 5, 10), 0)
    with Path(f"qc_bam/depth_{stage}.txt").open() as depths:
        for line in depths:
            depth = int(line.rsplit("\t", 1)[1])
            total_depth += depth
            bases += 1
            for threshold in breadth:
                breadth[threshold] += depth >= threshold
    assert bases == 5_000_000, f"Se esperaban 5 Mb, se observaron {bases}"
    total = int(stats["raw total sequences"])
    flagstat = {}
    for line in Path(f"qc_bam/flagstat_{stage}.txt").read_text().splitlines():
        passed, _, failed, label = line.split(maxsplit=3)
        label = label.split(" (")[0]
        flagstat[label] = int(passed) + int(failed)
    paired = flagstat["paired in sequencing"]
    counts.update({
        "Lecturas primarias": total,
        "Primarias mapeadas": flagstat["primary mapped"],
        "Mapping rate primario (%)": f'{100 * flagstat["primary mapped"] / total:.4f}',
        "Properly paired (registros)": flagstat["properly paired"],
        "Properly paired (%)": f'{100 * flagstat["properly paired"] / paired:.4f}',
        "Error rate": stats["error rate"],
        "Insert size medio (pb)": stats["insert size average"],
        "Insert size SD (pb)": stats["insert size standard deviation"],
        "Depth media (toda la referencia)": f"{total_depth / bases:.6f}",
    })
    for threshold, value in breadth.items():
        counts[f"Bases >= {threshold}X"] = value
        counts[f"Breadth >= {threshold}X (%)"] = f"{100 * value / bases:.5f}"
    rows[stage] = counts

with Path("resultados/comparacion.tsv").open("w") as out:
    print("Métrica\tOriginal\tFiltrado", file=out)
    for key in rows["before"]:
        print(key, rows["before"][key], rows["after"][key], sep="\t", file=out)
