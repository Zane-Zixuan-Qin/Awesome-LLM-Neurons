## Scope and sources

This collection covers neurons in language and multimodal models, including work on related feed-forward blocks, activation outliers, targeted lesions and sparsity. It includes preprints. Inclusion does not indicate peer review.

- **Coverage.** The opening collection uses the two years ending 16 December 2026. New papers accumulate from that point onward. Older submissions are retained. Dates refer to the first arXiv submission, even if the identifier belongs to the next announcement month.
- **Sources.** The backfill uses the [Cornell arXiv metadata snapshot](https://www.kaggle.com/datasets/Cornell-University/arxiv) (version 316, released December 12, 2026) and overlapping [arXiv API](https://info.arxiv.org/help/api/user-manual.html) results. Titles, authors, abstracts and subject codes come from arXiv. Full texts stay on arXiv.
- **Selection.** [Search queries](arxiv.py) collect candidate records. [Topic rules](scope.py) match titles and abstracts in a language-model context. The initial review removed clear false positives such as biomedical uses of the word “neuron” and standalone MLP classifiers. See [review exclusions](excluded.tsv). Adjacent work can match multiple topics. Papers using other vocabulary can be missed.
- **Updates.** GitHub Actions is scheduled at 04:23 UTC daily (12:23 in Beijing). It scans overlapping submission dates, expands the window after gaps and deduplicates by version-independent arXiv ID. An older paper revised after this window may require a fresh snapshot. Check the [run history](https://github.com/Zane-Zixuan-Qin/Awesome-LLM-Neurons/actions/workflows/daily.yml) for the actual run time.

## Using the data

Each [JSON](papers.json) record includes the arXiv ID and version, first submission date, title, ordered author names, full abstract, original arXiv categories and automatic topic labels. The canonical abstract and PDF URLs are `https://arxiv.org/abs/{id}` and `https://arxiv.org/pdf/{id}`.

The [BibTeX library](references.bib) and **Copy BibTeX** cite the conference paper when its proceedings entry has been [verified](update.py). The monthly archive links to that entry alongside the preprint. Both citation formats keep the arXiv ID in `eprint` and use the same key, such as `arxiv251010238`. For other records, the library cites the preprint. Check for a published version before citing.

From the repository root, run `python update.py` with Python 3.12 or newer to fetch recent submissions and regenerate the index. For a historical rebuild, use `python update.py --snapshot /path/to/arxiv.zip`, then run `python update.py` to catch up. The ZIP must contain `arxiv-metadata-oai-snapshot.json`. Run `python publish.py` to prepare the searchable site and static archives in `_site/`.

To suggest an addition or correction, [open an issue](https://github.com/Zane-Zixuan-Qin/Awesome-LLM-Neurons/issues) with the arXiv ID and an explanation of the neuron-level result. Changes to this section belong in `about.md`. The README, monthly records, JSON and bibliography are generated.

Thank you to arXiv for use of its open access interoperability.
