"""Cuenta registros con anotaciones VQSR definidas y presentes."""
from collections import Counter
from pathlib import Path
import re
import sys

FIELDS = ["QD", "MQ", "FS", "SOR", "MQRankSum", "ReadPosRankSum", "DP"]
header = Path(sys.argv[1]).read_text()
defined = set(re.findall(r"^##INFO=<ID=([^,]+),", header, flags=re.M))
print("tipo\tregistros\tINFO\tdefinido\tcon_dato\tsin_dato")
counts = {kind: Counter() for kind in ("SNP", "INDEL")}
for line in sys.stdin:
    kinds, *values = line.rstrip("\n").split("\t")
    for kind in set(kinds.upper().split(",")) & counts.keys():
        counter = counts[kind]
        counter["total"] += 1
        valid = [value != "." and "." not in value.split(",") for value in values]
        counter.update(field for field, present in zip(FIELDS, valid) if present)
        counter["PANEL_6"] += all(valid[:6])
for kind, counter in counts.items():
    for field in [*FIELDS, "PANEL_6"]:
        is_defined = set(FIELDS[:6]) <= defined if field == "PANEL_6" else field in defined
        print(kind, counter["total"], field, "sí" if is_defined else "no",
              counter[field], counter["total"] - counter[field], sep="\t")
