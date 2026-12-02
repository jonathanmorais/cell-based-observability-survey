# Cell-Based Architectures and Their Observability: A Tutorial and Overview — data and code

Open-science repository for the survey *Cell-Based Architectures and Their
Observability: A Tutorial and Overview*. It contains the paper, the full
systematic-review data behind it (search exports, title/abstract and full-text
screening logs, and data extraction), and the scripts that recompute every
empirical number the paper reports from its own review.

- **Paper:** [`paper/cell-based-observability-survey.pdf`](paper/cell-based-observability-survey.pdf)
  (Markdown source [`paper/paper.md`](paper/paper.md), LaTeX [`paper/main.tex`](paper/main.tex))
- **Repository:** https://github.com/jonathanmorais/cell-based-observability-survey
- **License:** [MIT](LICENSE)

## What the paper is

A tutorial and overview of cell-based (cellular / bulkhead) architectures and how
their isolation is observed. The evidence comes from a two-part structured
academic search plus checked engineering sources. The review itself followed a
PRISMA-style pipeline with two blinded reviewers, adjudication and quality
appraisal; all of that material is in this repository.

## Reproducing the numbers

The scripts use only the Python standard library (Python ≥ 3.10). The full run
is under one second.

```sh
make check      # print every recomputed number to the terminal (no extra tooling)
make all        # regenerate results/*.json, each with an osaudit provenance block
make verify     # run the osaudit open-science audit (must exit 0)
```

`make all` and `make verify` need [osaudit](https://github.com/ASSERT-KTH/osaudit):

```sh
uv tool install git+https://github.com/ASSERT-KTH/osaudit   # or: uv venv && uv pip install -e '.[dev]' from a clone
```

`make all` regenerates each file in [`results/`](results/) through `osaudit run`,
which records the command, the inputs and their SHA-256, the git commit and a
time anchor inside the file. `osaudit run` refuses to run on a tree with
uncommitted changes, so commit first, run `make all`, then commit the
regenerated `results/`.

## Where every number comes from (Gate 4)

Every empirical number the paper reports from its own systematic review is in a
committed results file, recomputed by a committed script from committed raw
data. The table maps the paper's claims to the command and the value.

| Paper claim | Command | Value in |
|---|---|---|
| 1,067 records identified (arXiv 80, Semantic Scholar 987) | `make results/prisma.json` | `results/prisma.json` → `search1.identified_total`, `.identified_arxiv`, `.identified_semantic_scholar` |
| 92 duplicates removed | `make results/prisma.json` | `search1.duplicates_removed` |
| **975 records** screened (title/abstract) | `make results/prisma.json` | `search1.records_screened` |
| 642 excluded, by code E1–E4 | `make results/prisma.json` | `search1.records_excluded`, `.excluded_by_code` |
| **106** records rated clearly eligible | `make results/prisma.json` | `search1.advanced_include` |
| **34** full texts assessed | `make results/prisma.json` | `search1.reports_assessed` |
| 11 full texts excluded | `make results/prisma.json` | `search1.reports_excluded` |
| **23** primary studies retained | `make results/prisma.json` / `results/quality.json` | `search1.studies_included` / `studies_included` |
| Cohen's **κ = 0.91** (title/abstract) | `make results/agreement.json` | `results/agreement.json` → `title_abstract.kappa` |
| Cohen's **κ = 0.93** (full text) | `make results/agreement.json` | `full_text.kappa` |
| **226** records after the keyword filter (Search 2) | `make results/search2.json` | `results/search2.json` → `candidates_after_keyword_filter` |
| **155** of them not seen in Search 1 | `make results/search2.json` | `new_not_in_search1` |
| **12** selected on title/abstract | `make results/search2.json` | `selected_on_title_abstract` |
| 2 systems papers added from web (Physalia, Shard Manager) | `make results/search2.json` | `added_from_web` |
| **17** fully analysed studies | `make results/quality.json` | `results/quality.json` → `studies_fully_analysed` |

**Numbers the review does not itself produce** — values quoted from the cited
engineering and academic sources (e.g. a Roblox cell of ~1,400 machines; 70% of
back-end traffic; a 38% vs 1.2% blast radius), the search-window years, and the
728 raw Search-2 records (the live API result set is not byte-reproducible
offline; the 226 post-filter candidates are committed) — are declared, each with
its reason and source, in [`osaudit.toml`](osaudit.toml) under `[[numbers.allow]]`.
The *five high / six low* quality tiers were a holistic reviewer judgement, not a
fixed threshold; `results/quality.json` emits the per-study seven-item scores for
transparency.

## osaudit (Gate 5)

The repository passes the osaudit open-science audit:

```sh
$ osaudit
$ echo $?
0
```

`osaudit` checks that every printed number traces to a results value, a
derivation or an allowed entry; that every results file carries a provenance
block that still holds; and that every structured file names its schema.
[`osaudit.toml`](osaudit.toml) declares the paper, the results files and their
instruments, and the allowed numbers.

## Layout

```
paper/            the paper (PDF, Markdown source, LaTeX)
data/raw/search1/ Search 1 (mesh observability & isolation): RIS exports, identification, duplicates
data/raw/search2/ Search 2 (cell architectures): candidates and selected records + the search script
data/screening/   title/abstract (TA_*) and full-text (FT_*) screening decision logs (CSV)
data/extraction/  per-study extraction records and the extraction form
protocol/         the review protocol, screening config and prompts
scripts/          the recompute scripts (stdlib only)
results/          recomputed aggregates, each with an osaudit provenance block
osaudit.toml      the open-science audit configuration
Makefile          make check | all | verify | clean
```

## Archiving

Before (or with) submission, archive a snapshot (e.g. on
[Zenodo](https://zenodo.org) or [Software Heritage](https://www.softwareheritage.org))
and add the DOI here.

## How to cite

Please cite the paper; a `CITATION.cff` / BibTeX entry will be added once the
preprint has a public identifier.
