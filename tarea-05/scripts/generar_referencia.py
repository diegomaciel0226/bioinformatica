"""Genera la referencia artificial de 5 Mb de la práctica."""
from pathlib import Path
from random import Random

rng = Random(42)
with Path("referencia/reference.fa").open("w") as fasta:
    for contig, length in (("chr1", 2_000_000), ("chr2", 1_500_000), ("chr3", 1_500_000)):
        fasta.write(f">{contig}\n")
        sequence = "".join(rng.choices("ACGT", weights=(30, 20, 20, 30), k=length))
        for start in range(0, length, 80):
            fasta.write(sequence[start:start + 80] + "\n")
