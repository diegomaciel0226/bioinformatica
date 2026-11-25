"""Consulta E-utilities para recuperar el registro humano TP53 y secuencias vinculadas."""
import argparse
from itertools import product
import json
import os
from pathlib import Path
import re
import time
import xml.etree.ElementTree as ET

from Bio import SeqIO
from io import StringIO
import pandas as pd
import requests

BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
QUERY = "TP53[Gene Name] AND Homo sapiens[Organism]"
TOOL = "bioinformatica_practica08"
GENE_ID = "7157"


class EntrezError(ValueError):
    """Respuesta incompleta o error de Entrez sin exponer datos de contacto."""


class Entrez:
    def __init__(self, email):
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) or re.search(
                r"@(example\.|ejemplo\.|.*\.example$)", email, re.I):
            raise EntrezError("Define NCBI_EMAIL con tu correo de contacto real.")
        self.email = email
        self.session = requests.Session()
        self.last_request = 0.0

    def __call__(self, utility, method="GET", **params):
        payload = {"email": self.email, "tool": TOOL, **params}
        data = {"params" if method == "GET" else "data": payload}
        for attempt in range(4):
            time.sleep(max(0.0, 0.36 - (time.monotonic() - self.last_request)))
            self.last_request = time.monotonic()
            try:
                reply = self.session.request(method, f"{BASE_URL}/{utility}.fcgi",
                                             timeout=(15, 90), **data)
            except requests.RequestException:
                delay = 2 ** attempt
                status = "error de conexión o timeout"
            else:
                if reply.ok:
                    return reply.text
                status = f"HTTP {reply.status_code}"
                if reply.status_code != 429 and reply.status_code < 500:
                    break
                delay = 2 ** attempt
                retry_after = reply.headers.get("Retry-After", "")
                if retry_after.isdigit():
                    delay = max(delay, min(60, int(retry_after)))
            if attempt < 3:
                time.sleep(delay)
        raise EntrezError(f"{utility}: {status}")


def as_json(text, kind):
    data = json.loads(text)
    if "error" in data or "ERROR" in data:
        raise EntrezError(f"{kind}: error en la respuesta JSON de NCBI")
    return data


def as_xml(text, kind):
    root = ET.fromstring(text)
    if root.tag.lower() == "error" or root.find(".//ERROR") is not None:
        raise EntrezError(f"{kind}: error en la respuesta XML de NCBI")
    return root


def search_gene(api):
    offset = 0
    while True:
        result = as_json(api("esearch", db="gene", term=QUERY, retmode="json",
                             retstart=offset, retmax=50), "ESearch")["esearchresult"]
        if GENE_ID in result["idlist"]:
            return GENE_ID
        offset += len(result["idlist"])
        if not result["idlist"] or offset >= int(result["count"]):
            raise EntrezError("ESearch no devolvió el Gene ID humano esperado.")


def check_gene(text, gene_id):
    root = as_xml(text, "EFetch Gene")
    expected = {"Gene-track_geneid": gene_id, "Gene-ref_locus": "TP53",
                "Org-ref_taxname": "Homo sapiens"}
    for tag, value in expected.items():
        if root.findtext(f".//{tag}") != value:
            raise EntrezError(f"El XML recuperado no confirmó {tag}={value}.")


def links(api, gene_id, database):
    reply = as_json(api("elink", dbfrom="gene", db=database, id=gene_id,
                        retmode="json"), "ELink")
    ids = {}
    for entry in reply.get("linksets", []):
        for group in entry.get("linksetdbs", []):
            if group["dbto"] == database:
                ids.update(dict.fromkeys(map(str, group["links"])))
    if not ids:
        raise EntrezError(f"ELink no devolvió identificadores para {database}.")
    return list(ids)


def post(api, database, ids):
    xml = as_xml(api("epost", method="POST", db=database, id=",".join(ids)), "EPost")
    history = {"WebEnv": xml.findtext("WebEnv"), "query_key": xml.findtext("QueryKey")}
    if not all(history.values()):
        raise EntrezError(f"EPost no devolvió un historial válido para {database}.")
    return history


def fasta_from_history(api, database, ids, page_size=50):
    records = {}
    for first in range(0, len(ids), 500):
        chunk = ids[first:first + 500]
        history = post(api, database, chunk)
        for offset in range(0, len(chunk), page_size):
            requested = min(page_size, len(chunk) - offset)
            text = api("efetch", db=database, rettype="fasta", retmode="text",
                       retstart=offset, retmax=requested, **history)
            if not text.lstrip().startswith(">"):
                raise EntrezError(f"EFetch no devolvió un FASTA para {database}.")
            page = list(SeqIO.parse(StringIO(text), "fasta"))
            if len(page) != requested:
                raise EntrezError(f"EFetch {database}: se pidieron {requested}, se recibieron {len(page)}.")
            for record in page:
                if not record.seq or (record.id in records and records[record.id].seq != record.seq):
                    raise EntrezError(f"Secuencia ausente o inconsistente para {record.id}.")
                records.setdefault(record.id, record)
    return records


def run(api, out, page_size=50):
    gene_id = search_gene(api)
    gene_xml = api("efetch", db="gene", id=gene_id, retmode="xml")
    check_gene(gene_xml, gene_id)
    history_xml = api("efetch", db="gene", retmode="xml", **post(api, "gene", [gene_id]))
    check_gene(history_xml, gene_id)
    nucleotides = fasta_from_history(api, "nuccore", links(api, gene_id, "nuccore"), page_size)
    proteins = fasta_from_history(api, "protein", links(api, gene_id, "protein"), page_size)
    mrna_ids = sorted(key for key in nucleotides if key.startswith(("NM_", "XM_")))
    protein_ids = sorted(key for key in proteins if key.startswith(("NP_", "XP_")))
    if not mrna_ids or not protein_ids:
        raise EntrezError("Faltan accesiones RefSeq de mRNA o proteína.")

    # Como en el enunciado, el FASTA principal de proteína conserva los resultados
    # completos de ELink. El FASTA adicional y ambas tablas se limitan a NP_ y XP_.
    out.mkdir(parents=True, exist_ok=True)
    for name, records in (
        ("tp53_mrna.fasta", [nucleotides[key] for key in mrna_ids]),
        ("tp53_proteins.fasta", proteins.values()),
        ("tp53_proteins_refseq.fasta", [proteins[key] for key in protein_ids]),
    ):
        SeqIO.write(records, out / name, "fasta")
    (out / "tp53_gene.xml").write_text(gene_xml, encoding="utf-8")
    (out / "tp53_gene_history.xml").write_text(history_xml, encoding="utf-8")
    # Producto cartesiano didáctico. Para verificar parejas se necesita evidencia CDS.
    table = pd.DataFrame(product([gene_id], mrna_ids, protein_ids),
                         columns=["GeneID", "mRNA_accession", "protein_accession"])
    for extension, delimiter in (("csv", ","), ("tsv", "\t")):
        table.to_csv(out / f"tp53_gene_mrna_protein_table.{extension}", sep=delimiter, index=False)
    print(f"Gene ID {gene_id}; {len(mrna_ids)} mRNA; {len(protein_ids)} proteínas RefSeq; "
          f"{len(proteins)} proteínas en total; {len(table)} combinaciones didácticas.")
    print(f"Salidas: {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent.parent
                        / ".evidencias/tarea-08/ncbi_results")
    args = parser.parse_args()
    try:
        run(Entrez(os.environ.get("NCBI_EMAIL", "")), args.output)
    except (EntrezError, ET.ParseError, KeyError, OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
