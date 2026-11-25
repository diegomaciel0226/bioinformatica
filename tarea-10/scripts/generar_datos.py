"""Genera FASTA y FASTQ haploides sintéticos. --cuatro agrega muestra4."""
import argparse
import gzip
from pathlib import Path
from random import Random

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--cuatro", action="store_true")
args = parser.parse_args()

rng = Random(42)
reference = "".join(rng.choices("ACGT", k=10_000))
samples = {"muestra1": 1500, "muestra2": 4200, "muestra3": 7800}
if args.cuatro:
    samples["muestra4"] = 9200

raw = Path("data/raw")
ref_dir = Path("data/reference")
raw.mkdir(parents=True, exist_ok=True)
ref_dir.mkdir(parents=True, exist_ok=True)
ref_file = ref_dir / "reference.fasta"
fasta = ">chrSynthetic\n" + "".join(reference[i:i + 80] + "\n" for i in range(0, len(reference), 80))
if not ref_file.exists() or ref_file.read_text() != fasta:
    ref_file.write_text(fasta)

with Path("data/variantes_esperadas.tsv").open("w") as truth:
    print("SAMPLE\tPOS\tREF\tALT", file=truth)
    for n, (sample, pos) in enumerate(samples.items(), 1):
        # Las lecturas de cada muestra son independientes de las demás.
        sample_rng = Random(42 + n)
        start = pos - 1
        ref = reference[start]
        alt = next(base for base in "ACGT" if base != ref)
        haplotype = reference[:start] + alt + reference[start + 1:]
        print(sample, pos, ref, alt, sep="\t", file=truth)
        path = raw / f"{sample}.fastq.gz"
        if path.exists():
            continue
        with path.open("wb") as compressed, gzip.GzipFile(
                fileobj=compressed, filename="", mode="wb", mtime=0) as fastq:
            for i in range(2000):
                offset = sample_rng.randint(0, len(reference) - 150)
                seq = haplotype[offset:offset + 150]
                fastq.write(f"@{sample}_read_{i + 1}\n{seq}\n+\n{'I' * 150}\n".encode())
        print(f"{path}: 2000 lecturas de 150 pb")
