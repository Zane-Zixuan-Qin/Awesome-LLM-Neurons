"""Build a standalone search page and crawlable, script-free monthly pages."""
import json
from collections import defaultdict
from html import escape
from pathlib import Path
from shutil import copyfile

from update import PROCEEDINGS, SITE


def article(p):
    aid = p["id"]
    citation = f'<a href="https://arxiv.org/bibtex/{aid}">BibTeX</a>'
    if aid in PROCEEDINGS:
        conf = PROCEEDINGS[aid]
        citation = (
            f'<a href="{conf["url"]}">{conf["venue"]} {conf["year"]}</a> · '
            f'<a href="{conf["bibtex"]}">Conference BibTeX</a> · '
            f'<a href="https://arxiv.org/bibtex/{aid}">arXiv BibTeX</a>'
        )
    return f"""<article id="p-{aid.replace('.', '')}">
<h2><a href="https://arxiv.org/abs/{aid}">{escape(p['title'])}</a></h2>
<p>{escape(', '.join(p['authors']))}</p>
<small>{p['date']} · arXiv:{aid} · {escape(', '.join(p['categories']))} ·
<a href="https://arxiv.org/pdf/{aid}">PDF</a> · {citation}</small>
<p><strong>{escape(' · '.join(p['topics']))}</strong></p>
<p>{escape(p['abstract'])}</p></article>"""


def page(title, body, filename):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Awesome LLM Neurons</title>
<link rel="canonical" href="{SITE}{filename}">
<style>body{{max-width:810px;margin:3rem auto;padding:0 5%;font:17px/1.6 system-ui;color:#142d45;background:#fafaf6;overflow-wrap:anywhere}}
a{{color:#96401e}}article{{padding:1rem 0;border-top:1px solid #cbd6db}}h1,h2{{font:normal 2.25rem/1.2 Georgia}}h2{{font-size:1.6rem}}h2 a{{color:inherit}}small{{color:#526577}}</style></head>
<body><nav><a href="./">Search Awesome LLM Neurons</a> · <a href="archive.html">All months</a> · <a href="references.bib">BibTeX library</a></nav>
<main><h1>{title}</h1>{body}</main></body></html>"""


def main():
    site = Path("_site")
    site.mkdir(exist_ok=True)
    for name in ("index.html", "papers.json", "references.bib"):
        copyfile(name, site / name)
    months = defaultdict(list)
    for paper in json.loads(Path("papers.json").read_text("utf-8")):
        months[paper["date"][:7]].append(paper)
    urls = ["", "archive.html"]
    links = []
    for month, papers in months.items():
        filename = f"{month}.html"
        urls.append(filename)
        links.append(f'<li><a href="{filename}">{month}</a> · {len(papers)} papers</li>')
        content = page(f"LLM neuron research · {month}", "\n".join(map(article, papers)), filename)
        (site / filename).write_text(content, encoding="utf-8")
    (site / "archive.html").write_text(page("Monthly archive", "<ul>" + "".join(links) + "</ul>", "archive.html"), encoding="utf-8")
    locs = "\n".join(f"  <url><loc>{SITE}{path}</loc></url>" for path in urls)
    (site / "sitemap.xml").write_text(f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{locs}\n</urlset>\n', encoding="utf-8")


if __name__ == "__main__":
    main()
