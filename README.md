# Local File Indexing and Search Engine

[Portfolio](https://amirnasresfahani01.github.io/amirnasresfahani01/) · [Interactive report](https://amirnasresfahani01.github.io/amirnasresfahani01/report-3.html) · [Download PDF](docs/project-report.pdf)

[![Automated checks](https://github.com/amirnasresfahani01/local-file-indexing-and-search-engine/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/amirnasresfahani01/local-file-indexing-and-search-engine/actions/workflows/tests.yml)

**Search file names and HTML text on your own computer, with nothing sent to a server.** The tool runs on Python's standard library and SQLite, and offers literal matching or BM25-ranked results.

[Run locally](#run-the-standalone-search) · [Benchmark data](docs/search-benchmark.json) · [Measurement method](docs/benchmark.md)

[![1,000 generated HTML files   •   Median elapsed time across three runs. Ubuntu 127.25 ms, Windows 406.28 ms](assets/results-summary.svg)](docs/measured-benchmark.md)

Both environments returned the expected paths. The runners differed in hardware, Python and SQLite versions, so the timing gap cannot be attributed to the operating system alone.

## Ranked search and desktop mode

Run `python ranked_search.py` for the Tk desktop window or `python ranked_search.py . "annual report"` for the top 20 results. SQLite FTS5 requires all query terms and gives filenames six times the body weight in BM25. The index lives in memory for one query. Python 3.12 with FTS5 is required, plus Tk for desktop mode. The measurements above cover the original literal search only.

## Run the standalone search

Use Python 3.12 from the repository root:

```bash
python search_files.py ./sample-files "invoice" --limit 10
```

Supply a directory you want to search. This standard-library command builds an
in-memory SQLite index of file names and text from UTF-8 HTML files up to 1 MiB.
It skips script and style contents. It does not evaluate CSS visibility or run JavaScript.
It prints relative paths, sorts matches deterministically, skips file symlinks and directory junctions,
and writes no database or file contents to disk. The historical MySQL example
is [documented separately](docs/mysql-history.md).

Run the synthetic tests with `python -B -m unittest discover -s tests -v`.

## Measured search performance

![Synthetic search benchmark](assets/search-benchmark.svg)

[Measured benchmark report](docs/measured-benchmark.md) · [Reproduction method](docs/benchmark.md)

## Original MySQL version

The project began as a MySQL-backed search tool. The [original source, schema and setup notes](docs/mysql-history.md) are kept for reference.

## Current scope

The standalone SQLite command and its synthetic tests run without MySQL.
The original MySQL functions are in `legacy/mysql_version/` and need your own
MySQL server and a short calling script. Incremental indexing is
a possible extension for larger collections.

## Contact

Amir Nasr Esfahani  
Professional profile: [LinkedIn](https://www.linkedin.com/in/amirnasresfahani/)

Code licence: [MIT](LICENSE).
