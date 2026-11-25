"""Comprueba datos de entrada y productos de las seis muestras."""
from pathlib import Path
import csv
from zipfile import ZipFile


def count(path):
    with path.open("rb") as handle:
        lines = sum(1 for _ in handle)
    assert lines % 4 == 0, path
    return lines // 4


def metrics(path):
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def qc_metric(filename):
    with ZipFile(filename) as report:
        data = report.read(f"{filename.stem}/fastqc_data.txt").decode().splitlines()
    idx = next(index for index, line in enumerate(data) if line.startswith(">>Per base sequence quality"))
    block = []
    for line in data[idx + 2:]:
        if line.startswith(">>"):
            break
        block.append(line.split("\t"))
    last_bin, last_mean, *_ = block[-1]
    return last_bin, last_mean


with Path("resultados/comparacion.tsv").open("w") as out:
    print("muestra\tmate\treads_pre\tpaired_post\tunpaired_post\tmedia_pb_pre\tmedia_pb_post"
          "\tultimo_bin_pre\tQ_media_pre\tultimo_bin_post\tQ_media_post", file=out)
    for index in range(1, 7):
        name = f"sample{index:02d}"
        before = metrics(Path(f"resultados/seqkit/{name}_antes.tsv"))
        after = metrics(Path(f"resultados/seqkit/{name}_despues.tsv"))
        assert len(before) == len(after) == 2
        assert after[0]["num_seqs"] == after[1]["num_seqs"]
        for mate, (pre, post) in enumerate(zip(before, after), 1):
            assert int(pre["num_seqs"]) == 25_000
            assert int(post["min_len"]) >= 50
            orphan = count(Path(f"resultados/trimmed/{name}_R{mate}_unpaired.fastq"))
            start = Path(f"resultados/fastqc_pre/{name}_R{mate}_fastqc.zip")
            end = Path(f"resultados/fastqc_post/{name}_R{mate}_paired_fastqc.zip")
            print(name, mate, pre["num_seqs"], post["num_seqs"], orphan,
                  pre["avg_len"], post["avg_len"], *qc_metric(start), *qc_metric(end),
                  sep="\t", file=out)
assert Path("resultados/multiqc/multiqc_report.html").stat().st_size > 1000
print("Seis muestras verificadas y reporte MultiQC presente.")
