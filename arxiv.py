"""Read arXiv Atom pages and the Cornell arXiv metadata snapshot."""
import json
import re
import time
import xml.etree.ElementTree as ET
from datetime import date
from email.utils import parsedate_to_datetime
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zipfile import ZipFile

START = date(2024, 12, 16)
ENDPOINT = "https://export.arxiv.org/api/query"
CLIENT = "Awesome-LLM-Neurons/1.0 (+https://github.com/Zane-Zixuan-Qin/Awesome-LLM-Neurons)"
QUERIES = [
    'all:neuron OR all:neurons OR all:neuronal OR all:MLP OR all:MLPs OR all:FFN OR all:FFNs OR all:"feed forward" OR all:outliers OR all:"super weight" OR all:"massive activations" OR all:"activation sparsity"',
    'all:"super weights" OR all:"massive activation" OR all:"outlier dimension" OR all:"outlier channel" OR all:"activation outlier" OR all:"activation spike" OR all:"activation spikes" OR all:"down projection" OR all:feedforward OR all:"sparse activation" OR all:lesioning OR all:superneurons',
    'all:"language impairment" OR all:"sparse activations" OR all:lesioned OR all:aphasia OR all:"outlier feature" OR all:"down_proj" OR all:subneurons',
]


def clean(text):
    return " ".join(text.split())


def from_atom(entry):
    identifier = entry.findtext("{*}id").rsplit("/", 1)[1]
    paper_id, version = re.fullmatch(r"(\d{4}\.\d{5})v(\d+)", identifier).groups()
    return {
        "id": paper_id,
        "title": clean(entry.findtext("{*}title")),
        "authors": [clean(a.text) for a in entry.findall("{*}author/{*}name")],
        "date": entry.findtext("{*}published")[:10],
        "version": int(version),
        "abstract": clean(entry.findtext("{*}summary")),
        "categories": [c.attrib["term"] for c in entry.findall("{*}category")],
    }


def recent(start, end):
    # arXiv permits one request every three seconds, with a single connection.
    first = True
    for terms in QUERIES:
        search = f"({terms}) AND submittedDate:[{start:%Y%m%d}0000 TO {end:%Y%m%d}2359]"
        offset = 0
        seen = set()
        while True:
            params = urlencode(dict(search_query=search, max_results=250,
                                    sortBy="submittedDate", sortOrder="ascending", start=offset))
            if not first:
                time.sleep(3.2)
            first = False
            request = Request(f"{ENDPOINT}?{params}", headers={"User-Agent": CLIENT})
            with urlopen(request, timeout=120) as response:
                root = ET.parse(response).getroot()
            total = int(root.findtext("{*}totalResults"))
            entries = root.findall("{*}entry")
            if not entries and offset < total:
                raise ValueError(f"Empty arXiv page at offset {offset} of {total}")
            for entry in entries:
                paper = from_atom(entry)
                seen.add(paper["id"])
                yield paper
            offset += len(entries)
            if offset >= total:
                if len(seen) != total:
                    raise ValueError(f"Expected {total} distinct arXiv IDs, received {len(seen)}")
                print(f"{start} to {end}: fetched {total} records")
                break


def snapshot(path):
    with ZipFile(path) as archive, archive.open("arxiv-metadata-oai-snapshot.json") as f:
        for line in f:
            record = json.loads(line)
            if record["id"][:4] < "2412" or not record["id"][:4].isdigit():
                continue
            versions = record["versions"]
            submitted = parsedate_to_datetime(versions[0]["created"]).date()
            if submitted < START:
                continue
            text = clean(record["title"] + " " + record["abstract"]).lower()
            if not any(term in text for term in ("neuron", "ffn", "mlp", "feed", "outlier",
                    "massive", "super weight", "super-weight", "activation sp", "sparse activ",
                    "down proj", "down_proj", "down-proj", "lesion", "language impairment")):
                continue
            yield {
                "id": record["id"],
                "title": clean(record["title"]),
                "authors": [clean(" ".join((a[1], a[0], a[2]))) for a in record["authors_parsed"]],
                "date": submitted.isoformat(),
                "version": int(versions[-1]["version"][1:]),
                "abstract": clean(record["abstract"]),
                "categories": record["categories"].split(),
            }
