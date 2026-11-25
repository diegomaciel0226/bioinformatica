"""Verifica CRC y tamaño de cada miembro BGZF, con offsets comprimidos de errores."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import islice
from pathlib import Path
import zlib


def blocks(filename):
    with filename.open("rb") as source:
        while header := source.read(18):
            offset = source.tell() - len(header)
            if len(header) != 18 or header[:4] != b"\x1f\x8b\x08\x04" or header[12:16] != b"BC\x02\x00":
                raise ValueError(f"Cabecera BGZF inválida en offset {offset}")
            size = int.from_bytes(header[16:18], "little") + 1
            if size < 26:
                raise ValueError(f"Tamaño inválido en offset {offset}")
            rest = source.read(size - 18)
            if len(rest) != size - 18:
                raise ValueError(f"Bloque truncado en offset {offset}")
            yield offset, header + rest


def batched(iterator, size):
    while batch := tuple(islice(iterator, size)):
        yield batch


def verify(batch):
    errors = []
    for offset, member in batch:
        try:
            zlib.decompress(member, 31)
        except zlib.error as error:
            errors.append((offset, len(member), str(error)))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bgzf", type=Path)
    args = parser.parse_args()
    print("offset_comprimido\ttamaño_bloque\terror", flush=True)
    errors = 0
    batches = batched(blocks(args.bgzf), 128)
    with ThreadPoolExecutor(max_workers=4) as pool:
        # Sólo conserva ocho lotes en memoria a la vez.
        for window in batched(batches, 8):
            for bad in pool.map(verify, window):
                for error in bad:
                    print(*error, sep="\t", flush=True)
                errors += len(bad)
    print(f"# Errores: {errors}")
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
