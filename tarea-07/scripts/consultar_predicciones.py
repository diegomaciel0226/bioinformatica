"""Consulta gnomAD v4 para las cinco fichas originales y guarda respuestas completas."""
import argparse
import csv
from pathlib import Path
import time

import requests

from integrar_anotaciones import KEY, EXTERNAL, EXTERNAL_SOURCES, export

API = "https://gnomad.broadinstitute.org/api"
QUERY = """
query Variante($id: String!) {
  variant(variantId: $id, dataset: gnomad_r4) {
    variant_id reference_genome
    joint { ac an populations { id ac an } filters }
    exome { ac an }
    genome { ac an }
    in_silico_predictors { id value flags }
  }
}
"""


def finite_score(value, minimum, maximum):
    score = float(value)
    if minimum <= score <= maximum:
        return score
    raise ValueError(f"Puntuación fuera de rango: {value}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("anotaciones", type=Path)
    args = parser.parse_args()
    folder = args.anotaciones
    raw_dir = folder / "gnomad_json"
    raw_dir.mkdir(exist_ok=True)
    with (folder / "cinco_variantes.tsv").open(newline="") as handle:
        variants = list(csv.DictReader(handle, delimiter="\t"))
    if len(variants) != 5:
        parser.error("Se esperaban cinco variantes.")

    populations, predictions, statuses = [], [], []
    with requests.Session() as session:
        for variant in variants:
            row = {field: variant[field] for field in KEY}
            name = "-".join(row.values())
            endpoint = f"https://gnomad.broadinstitute.org/variant/{name}?dataset=gnomad_r4"
            try:
                reply = session.post(API, json={"query": QUERY, "variables": {"id": name}},
                                     timeout=(15, 45))
                (raw_dir / f"{name}.json").write_text(reply.text, encoding="utf-8")
                reply.raise_for_status()
                result = reply.json()
                match = (result.get("data") or {}).get("variant")
                if result.get("errors") or match is None:
                    messages = " | ".join(error["message"] for error in result.get("errors", []))
                    statuses.append(dict(row, consulta="sin resultado", detalle=messages, URL=endpoint))
                    continue
                if match["reference_genome"] != "GRCh38" or match["variant_id"] != name:
                    raise ValueError("La clave o el ensamblaje no coincidieron.")
                joint = match["joint"]
                if joint and joint["an"]:
                    row["gnomAD_AF"] = joint["ac"] / joint["an"]
                    row["gnomAD_fuente"] = f"gnomAD v4 joint AC={joint['ac']} AN={joint['an']}"
                    for pop in joint["populations"] or []:
                        populations.append(dict(row, grupo=pop["id"], AC=pop["ac"], AN=pop["an"],
                                                AF=pop["ac"] / pop["an"] if pop["an"] else "",
                                                filtro=";".join(joint["filters"] or [])))
                for predictor in match["in_silico_predictors"] or []:
                    kind, value = predictor["id"], predictor["value"]
                    if value is None:
                        continue
                    if kind == "cadd":
                        row["CADD_PHRED"] = finite_score(value, 0, 100)
                        row["CADD_fuente"] = "gnomAD v4 in_silico_predictors:cadd"
                    if kind in ("revel", "revel_max") and any("missense_variant" in variant[field]
                                               for field in ("SnpEff_consecuencias", "VEP_consecuencias")):
                        row["REVEL"] = finite_score(value, 0, 1)
                        row["REVEL_fuente"] = f"gnomAD v4 in_silico_predictors:{kind}"
                predictions.append(row)
                statuses.append(dict(row, consulta="coincidencia exacta", detalle="", URL=endpoint))
                print(name, {key: row[key] for key in EXTERNAL if key in row})
            except (requests.RequestException, ValueError, KeyError) as error:
                statuses.append(dict(row, consulta="error", detalle=str(error), URL=endpoint))
                print(f"{name}: {error}")
            finally:
                time.sleep(0.5)
    export(folder / "predicciones.tsv", predictions, (*KEY, *EXTERNAL, *EXTERNAL_SOURCES), "\t")
    export(folder / "gnomad_poblaciones.tsv", populations, (*KEY, "grupo", "AC", "AN", "AF", "filtro"), "\t")
    export(folder / "gnomad_consultas.tsv", statuses, (*KEY, "consulta", "detalle", "URL"), "\t")
    if any(row["consulta"] == "error" for row in statuses):
        raise SystemExit("Alguna consulta externa falló. Revisar gnomad_consultas.tsv.")


if __name__ == "__main__":
    main()
