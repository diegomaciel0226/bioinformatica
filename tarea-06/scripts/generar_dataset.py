"""Genera la referencia, los dos haplotipos, la verdad y las regiones BED."""
from pathlib import Path
from random import Random

LENGTH = 500_000
rng = Random(42)
reference = list(rng.choices("ACGT", k=LENGTH))
repeats = [(130_000, 131_000), (300_000, 301_000), (440_000, 441_000)]
repeat_sequence = rng.choices("ACGT", k=1_000)
for start, end in repeats:
    reference[start:end] = repeat_sequence
reference = "".join(reference)


def fasta(path, contig, sequence):
    with Path(path).open("w") as out:
        out.write(f">{contig}\n")
        for i in range(0, len(sequence), 80):
            out.write(sequence[i:i + 80] + "\n")


def bed(name, intervals):
    with Path(f"bed/{name}.bed").open("w") as out:
        for start, end, label in sorted(intervals):
            print("chr1", start, end, label, sep="\t", file=out)


genes = [(start, start + 24_000, f"gene{n:02d}")
         for n, start in enumerate(range(10_000, 470_000, 42_000), 1)]
exons = [(start + offset, start + offset + 2_400, f"{gene}_exon{i}")
         for start, _, gene in genes for i, offset in enumerate((0, 8_000, 18_000), 1)]
targets = [(max(0, start - 250), end + 250, f"target_{name}") for start, end, name in exons]
bed("genes", genes)
bed("exons", exons)
bed("targets", targets)
bed("repeats", [(start, end, f"repeat{n}") for n, (start, end) in enumerate(repeats, 1)])

types = ["SNP"] * 250 + ["INS"] * 20 + ["DEL"] * 20
rng.shuffle(types)
# Incluye 12 sitios deliberados en las copias repetidas. Los demás están separados
# al menos 50 pb entre sí para que dos eventos no editen las mismas bases.
repeat_positions = [start + offset for start, _ in repeats for offset in (116, 320, 580, 842)]
positions = rng.sample([p for p in range(100, LENGTH - 100, 50)
                        if not any(start - 100 <= p < end + 100 for start, end in repeats)], 278)
variants = []
for start, kind in zip(sorted(positions + repeat_positions), types):
    ref = reference[start]
    if kind == "SNP":
        alt = rng.choice([base for base in "ACGT" if base != ref])
    elif kind == "INS":
        alt = ref + "".join(rng.choices("ACGT", k=rng.randint(1, 8)))
    else:
        ref = reference[start:start + 1 + rng.randint(1, 8)]
        alt = ref[0]
    gt = "1/1" if rng.random() < 0.35 else "0/1"
    variants.append((start, ref, alt, kind, gt))

fasta("referencia/reference.fa", "chr1", reference)
for idx in (1, 2):
    parts = []
    cursor = 0
    for start, ref, alt, _, gt in variants:
        parts.extend((reference[cursor:start], alt if gt[idx * 2 - 2] == "1" else ref))
        cursor = start + len(ref)
    parts.append(reference[cursor:])
    # Los IDs distintos de ART evitan nombres de pares repetidos entre haplotipos.
    fasta(f"haplotipos/hap{idx}.fa", f"hap{idx}_chr1", "".join(parts))

with Path("truth/truth_variants.vcf").open("w") as out:
    out.write(f"""##fileformat=VCFv4.2
##contig=<ID=chr1,length={LENGTH}>
##INFO=<ID=TYPE,Number=1,Type=String,Description="Tipo de variante sintética">
##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotipo">
#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSAMPLE
""")
    for n, (start, ref, alt, kind, gt) in enumerate(variants, 1):
        print("chr1", start + 1, f"VAR{n}", ref, alt, ".", "PASS", f"TYPE={kind}",
              "GT", gt, sep="\t", file=out)
print(f"Referencia: {LENGTH:,} pb. Verdad: {len(variants)} alelos (250 SNP, 20 INS, 20 DEL).")
