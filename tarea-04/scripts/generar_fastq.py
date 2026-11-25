"""Genera seis pares de FASTQ con adaptador y caída de calidad 3′."""
from pathlib import Path
from random import Random

rng = Random(42)
adapter = "".join(Path("config/adaptadores.fa").read_text().splitlines()[1:])
data = Path("datos")
data.mkdir(exist_ok=True)

def record(sample, read, mate):
    sequence = "".join(rng.choices("ACGT", k=150))
    if rng.random() < 0.15:
        length = rng.randint(12, len(adapter))
        sequence = sequence[:-length] + adapter[:length]
    quality = "I" * 150
    if rng.random() < 0.35:
        start = rng.randint(95, 120)
        quality = quality[:start] + "".join(chr(rng.randint(10, 25) + 33)
                                               for _ in range(150 - start))
    return f"@{sample}_read{read}/{mate}\n{sequence}\n+\n{quality}\n"

with Path("muestras.tsv").open("w") as samples:
    for number in range(1, 7):
        name = f"sample{number:02d}"
        r1 = data / f"{name}_R1.fastq"
        r2 = data / f"{name}_R2.fastq"
        with r1.open("w") as left, r2.open("w") as right:
            for idx in range(1, 25_001):
                left.write(record(name, idx, 1))
                right.write(record(name, idx, 2))
        print(name, r1, r2, sep="\t", file=samples)
        print(f"{name}: 25,000 pares de 150 pb")
