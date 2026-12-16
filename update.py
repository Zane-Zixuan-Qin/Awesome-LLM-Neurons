import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path
from urllib.parse import quote

from arxiv import START, recent, snapshot
from scope import classify

SITE = "https://zane-zixuan-qin.github.io/Awesome-LLM-Neurons/"
REPO = "https://github.com/Zane-Zixuan-Qin/Awesome-LLM-Neurons"
DATA = Path("papers.json")
PROCEEDINGS = {
    "2510.10238": {
        "venue": "ICLR",
        "booktitle": "International Conference on Learning Representations",
        "year": 2026,
        "volume": 2026,
        "pages": "155536--155564",
        "url": "https://proceedings.iclr.cc/paper_files/paper/2026/hash/fba326de14793ec69b34f5dd8bff205a-Abstract-Conference.html",
        "bibtex": "https://proceedings.iclr.cc/paper_files/paper/10126-/bibtex",
    },
}


def collect(records):
    excluded = {line.split("\t")[0] for line in Path("excluded.tsv").read_text("utf-8").splitlines()}
    selected = {}
    for paper in records:
        aid = paper["id"]
        if aid in excluded or paper["date"] < START.isoformat():
            continue
        if not re.fullmatch(r"\d{4}\.\d{5}", aid) or not all(
            paper[k] for k in ("title", "authors", "date", "abstract", "categories")
        ):
            raise ValueError(f"Invalid arXiv metadata for {aid}")
        topics = classify(paper["title"], paper["abstract"], paper["categories"])
        if topics:
            paper["topics"] = topics
            selected[aid] = paper
    return sorted(selected.values(), key=lambda p: (p["date"], p["id"]), reverse=True)


def bibtex(p):
    aid = p["id"]
    title = re.sub(r"(?<!\\)([&%#])", r"\\\1", p["title"])
    authors = " and ".join(p["authors"]).replace("&", r"\&")
    kind = "misc"
    year = p["date"][:4]
    url = f"https://arxiv.org/abs/{aid}"
    publication = ""
    if aid in PROCEEDINGS:
        conf = PROCEEDINGS[aid]
        kind = "inproceedings"
        year = conf["year"]
        url = conf["url"]
        publication = (
            f"  booktitle = {{{conf['booktitle']}}},\n"
            f"  volume = {{{conf['volume']}}},\n"
            f"  pages = {{{conf['pages']}}},\n"
        )
    return (
        f"@{kind}{{arxiv{aid.replace('.', '')},\n"
        f"  title = {{{{{title}}}}},\n"
        f"  author = {{{authors}}},\n"
        f"{publication}"
        f"  year = {{{year}}},\n"
        f"  eprint = {{{aid}}},\n"
        "  archivePrefix = {arXiv},\n"
        f"  primaryClass = {{{p['categories'][0]}}},\n"
        f"  url = {{{url}}}\n"
        "}"
    )


def md(text):
    return re.sub(r"([\\`*_\[\]|])", r"\\\1", escape(text, quote=False))


def entry(p):
    aid = p["id"]
    citation = f"[BibTeX](https://arxiv.org/bibtex/{aid})"
    if aid in PROCEEDINGS:
        conf = PROCEEDINGS[aid]
        citation = f"[{conf['venue']} {conf['year']}]({conf['url']}) · [Conference BibTeX]({conf['bibtex']}) · [arXiv BibTeX](https://arxiv.org/bibtex/{aid})"
    return f"""<a id="p-{aid.replace('.', '')}"></a>
## {md(p['title'])}

{md(', '.join(p['authors']))}

{p['date']} · [arXiv:{aid}](https://arxiv.org/abs/{aid}) · [PDF](https://arxiv.org/pdf/{aid}) · {citation} · {", ".join(p['categories'])}

**{' · '.join(p['topics'])}**

{md(p['abstract'])}
"""


def render(papers):
    months = defaultdict(list)
    for p in papers:
        months[p["date"][:7]].append(p)
    Path("papers").mkdir(exist_ok=True)
    for month, batch in months.items():
        header = f"# {month} · LLM neuron research\n\n[All months](../README.md) · [Search the collection]({SITE}) · {len(batch)} papers\n\n"
        Path(f"papers/{month}.md").write_text(header + "\n".join(map(entry, batch)), encoding="utf-8")

    counts = Counter(t for p in papers for t in p["topics"])
    topics = "\n".join(f"| [{t}]({SITE}?topic={quote(t)}) | {n} |" for t, n in counts.most_common())
    latest = "\n".join(f"- {p['date']} · [{md(p['title'])}](https://arxiv.org/abs/{p['id']}) · [PDF](https://arxiv.org/pdf/{p['id']})" for p in papers[:10])
    archive = []
    for year in sorted({month[:4] for month in months}, reverse=True):
        links = [f"[{m} ({len(group)})](papers/{m}.md)" for m, group in months.items() if m.startswith(year)]
        archive.append(f"**{year}**\n\n" + " · ".join(links))
    intro = f"""# Awesome LLM Neurons

An open reading list on individual neurons and related mechanisms in large language models and multimodal LLMs. Explore how researchers locate neurons, test causal effects and study knowledge, reasoning, multilinguality, safety, activation outliers and sparsity. To compare approaches, see [LLM neuron localization: methods and evidence](https://zane-zixuan-qin.github.io/The-Achilles-Heel-of-LLMs/llm-neuron-localization/).

**[Search {len(papers):,} papers]({SITE})** · [BibTeX library](references.bib) · [JSON dataset](papers.json) · [Daily update status]({REPO}/actions/workflows/daily.yml)

First submissions from **{START}** onward. Latest matching submission **{papers[0]['date']}**. All dates are UTC.

## Latest papers

{latest}

## Browse by topic

| Topic | Papers |
| --- | ---: |
{topics}

Each paper can have several topic labels. Counts overlap.

## Monthly archive

""" + "\n\n".join(archive)
    Path("README.md").write_text(intro + "\n\n" + Path("about.md").read_text("utf-8"), encoding="utf-8")
    Path("references.bib").write_text("\n\n".join(map(bibtex, papers)) + "\n", encoding="utf-8")
    rows = (json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in papers)
    DATA.write_text("[\n" + ",\n".join(rows) + "\n]\n", encoding="utf-8")
    print(f"{len(papers)} papers across {len(months)} monthly archives")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", type=Path, help="Build from a Cornell arXiv metadata ZIP")
    args = parser.parse_args()
    if args.snapshot:
        papers = collect(snapshot(args.snapshot))
    else:
        existing = json.loads(DATA.read_text("utf-8"))
        end = datetime.now(timezone.utc).date()
        newest = datetime.fromisoformat(existing[0]["date"]).date()
        start = max(START, min(end - timedelta(days=10), newest - timedelta(days=3)))
        fresh = list(recent(start, end))
        if not fresh:
            raise ValueError("No candidate papers in the entire update window")
        papers = collect(existing + fresh)
        print(f"Net change: {len(papers) - len(existing):+d}")
    render(papers)


if __name__ == "__main__":
    main()
