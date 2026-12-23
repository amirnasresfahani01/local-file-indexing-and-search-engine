# Local File Indexing and Search Engine

[Portfolio](https://amirnasresfahani01.github.io/amirnasresfahani01/) · [Interactive report](https://amirnasresfahani01.github.io/amirnasresfahani01/report-3.html) · [Download PDF](docs/project-report.pdf)

[![Automated checks](https://github.com/amirnasresfahani01/local-file-indexing-and-search-engine/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/amirnasresfahani01/local-file-indexing-and-search-engine/actions/workflows/tests.yml)

A Python command-line prototype for local file-name and HTML-text search, with a standalone SQLite implementation and historical MySQL examples.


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
is documented separately below.

Run the synthetic tests with `python -B -m unittest discover -s tests -v`.

## Measured search performance

![Synthetic search benchmark](assets/search-benchmark.svg)

[Measured benchmark report](docs/measured-benchmark.md) · [Reproduction method](docs/benchmark.md)

## Historical MySQL workflow

The original MySQL example demonstrates the following workflow. It is separate from the current standalone SQLite command above:

1. Walk through a local directory and its subdirectories.
2. Collect each file's name, path, extension, size and modification time.
3. Extract text from HTML with BeautifulSoup; read plain text from `.txt`, `.log` and `.csv` files.
4. Store the collected data in a MySQL table.
5. Search file names and HTML contents, then display matching files in a Rich terminal table.

## Historical source files

The original Python functions are stored in files without a `.py` extension:

| File | Contents |
| --- | --- |
| [Loading DB Code](Loading%20DB%20Code) | `insert_files_into_table(directory, connection)`: directory traversal, text extraction and database inserts |
| [Search Engine Code](Search%20Engine%20Code) | `search_word_in_directory(connection, target_word)`: matching and terminal results |
| [DB Schema.sql](DB%20Schema.sql) | MySQL schema for database `search1` and table `all_files` |
| [Directory List](Directory%20List) | Example directory listing from the original development environment |
| `Only FN.png`, `Only HTML.png`, `FN & HTML.png`, `Non Exist.png` | Screenshots of example searches |

Review the two source files above for the historical MySQL implementation. For the current standalone implementation, start with [`search_files.py`](search_files.py) and the [benchmark methodology](docs/benchmark.md).

## Implementation details

### Loading files

The loader uses `os.walk` to visit nested directories. For HTML files, it calls `BeautifulSoup(html_content, "html.parser").get_text()`. It also reads UTF-8 text from TXT, LOG and CSV files. Other file types keep their metadata and a placeholder in the content column.

Rows are inserted into `all_files` with parameterized SQL values. The connection is committed after loading.

**Reload behavior:** the current loader begins with `TRUNCATE TABLE all_files`. It replaces the indexed collection rather than adding to an existing index. Use a dedicated development database.

### Searching

The search function fetches rows from `all_files` and performs case-insensitive substring matching in Python. A row matches if the query occurs in its file name or in its HTML text.

HTML occurrence counts use `str.count`: they are substring counts, rather than tokenized whole-word counts. TXT, LOG and CSV text is stored by the loader but is not searched by the current search function.

Results include the file name, full path, type, size, modification time and HTML occurrence count, displayed using Rich.

## Historical MySQL environment and setup

The schema was exported from MySQL 8.0.37. The Python code uses:

- `mysql-connector-python` for database access
- `beautifulsoup4` for HTML text extraction
- `rich` for terminal output
- Python standard-library modules `os` and `datetime`

Clone the repository and install dependencies in your own virtual environment:

~~~bash
git clone https://github.com/amirnasresfahani01/local-file-indexing-and-search-engine.git
cd local-file-indexing-and-search-engine
python -m pip install mysql-connector-python beautifulsoup4 rich
~~~

The historical MySQL implementation contains function excerpts and a schema, rather than a complete MySQL command-line application. There is currently no bundled MySQL command-line entry point. Use the standalone command above for a demonstration without MySQL.

To assemble a local demonstration:

1. Review `DB Schema.sql` and import it into a dedicated MySQL development environment. The supplied dump creates/selects `search1` and drops/recreates `all_files`.
2. Put the two Python functions into a local Python module.
3. Add the imports used by those functions:

~~~python
import os
from datetime import datetime

import mysql.connector
from bs4 import BeautifulSoup
from rich.console import Console
from rich.table import Table
~~~

4. Supply the missing `highlight_text(text, query)` helper called by the search function. To review matching without highlighting, a local helper can simply return `text`.
5. Create a MySQL connection to `search1` using your own local credentials.
6. Call `insert_files_into_table(directory, connection)` on a small test directory, then `search_word_in_directory(connection, target_word)`.
7. Close the connection when finished.

Do not commit database credentials or personal documents used for testing.

## Current scope

The standalone SQLite command and its synthetic tests run without MySQL.
The historical MySQL excerpts need a caller and the original highlighting
helper to reproduce the screenshot workflow. Incremental indexing and
full-text search are possible extensions for larger collections.

## Contact

Amir Nasr Esfahani  
Professional profile: [LinkedIn](https://www.linkedin.com/in/amirnasresfahani/)
