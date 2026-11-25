"""Comprueba ref, lecturas, alineamiento, VCF, cobertura, MAPQ y FastQC por muestra."""
import csv
import gzip
import subprocess
import sys
import zipfile
from pathlib import Path

truth = csv.DictReader(Path("data/variantes_esperadas.tsv").open(), delimiter="\t")
columns = ["muestra", "lecturas", "mapeadas", "mapq_media", "mapq_ge_30",
           "declarada", "detectadas", "dp_media", "dp_min", "dp_max", "dp_ceros", "GC", "FastQC"]
print(*columns, sep="\t")
for row in truth:
    name = row["SAMPLE"]
    if len(sys.argv) > 1 and name not in sys.argv[1:]:
        continue
    with gzip.open(f"data/raw/{name}.fastq.gz", "rt") as fastq:
        records = 0
        for identifier in fastq:
            sequence, separator, qualities = (next(fastq).rstrip() for _ in range(3))
            assert identifier.startswith("@") and separator == "+"
            assert len(sequence) == len(qualities) == 150
            records += 1
    assert records == 2000, (name, records)
    bam = f"results/alignment/{name}.bam"
    subprocess.run(["samtools", "quickcheck", bam], check=True)
    mapeadas = int(subprocess.check_output(["samtools", "view", "-c", "-F", "2308", bam]))
    vcf = f"results/variants/{name}.vcf.gz"
    observed = subprocess.check_output(
        ["bcftools", "query", "-f", "%CHROM:%POS:%REF>%ALT\\n", vcf], text=True).splitlines()
    assert int(subprocess.check_output(["bcftools", "index", "-n", vcf])) == len(observed)
    expected = f'chrSynthetic:{row["POS"]}:{row["REF"]}>{row["ALT"]}'
    assert observed == [expected], (name, observed, expected)
    depths = [int(line.split()[-1]) for line in Path(
        f"results/statistics/{name}_coverage.tsv").read_text().splitlines()]
    assert len(depths) == 10_000
    mapq = dict(line.split("\t") for line in Path(
        f"results/statistics/{name}_mapq.txt").read_text().splitlines())
    assert int(mapq["reads_analizadas"]) <= mapeadas
    with zipfile.ZipFile(f"results/qc/{name}_fastqc.zip") as report:
        qc = report.read(f"{name}_fastqc/fastqc_data.txt").decode()
        assert "Total Sequences\t2000" in qc
        gc = next(line.split("\t")[1] for line in qc.splitlines() if line.startswith("%GC\t"))
        modules = "; ".join(f"{line.split(chr(9))[0][2:]}={line.split(chr(9))[1]}"
                            for line in qc.splitlines() if line.startswith(">>") and "\t" in line)
    assert Path(f"results/qc/{name}_fastqc.html").stat().st_size > 1000
    print(name, records, mapeadas, mapq["MAPQ_media"], mapq["MAPQ_ge_30"],
          expected, ";".join(observed), sum(depths) / len(depths), min(depths),
          max(depths), depths.count(0), gc, modules, sep="\t")
