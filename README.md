# Local File Indexing and Search Engine

An academic Python/MySQL project by Amir Nasr Esfahani for collecting local file metadata and searching file names and HTML text.

## Project at a glance

The project demonstrates a simple workflow:

1. Walk through a local directory and its subdirectories.
2. Collect each file's name, path, extension, size and modification time.
3. Extract text from HTML with BeautifulSoup; read plain text from `.txt`, `.log` and `.csv` files.
4. Store the collected data in a MySQL table.
5. Search file names and HTML contents, then display matching files in a Rich terminal table.

## Source files

The original Python functions are stored in files without a `.py` extension:

| File | Contents |
| --- | --- |
| [Loading DB Code](Loading%20DB%20Code) | `insert_files_into_table(directory, connection)`: directory traversal, text extraction and database inserts |
| [Search Engine Code](Search%20Engine%20Code) | `search_word_in_directory(connection, target_word)`: matching and terminal results |
| [DB Schema.sql](DB%20Schema.sql) | MySQL schema for database `search1` and table `all_files` |
| [Directory List](Directory%20List) | Example directory listing from the original development environment |
| `Only FN.png`, `Only HTML.png`, `FN & HTML.png`, `Non Exist.png` | Screenshots of example searches |

Start with the two source files above to review the implementation.

## Implementation details

### Loading files

The loader uses `os.walk` to visit nested directories. For HTML files, it calls `BeautifulSoup(html_content, "html.parser").get_text()`. It also reads UTF-8 text from TXT, LOG and CSV files. Other file types keep their metadata and a placeholder in the content column.

Rows are inserted into `all_files` with parameterized SQL values. The connection is committed after loading.

**Reload behavior:** the current loader begins with `TRUNCATE TABLE all_files`. It replaces the indexed collection rather than adding to an existing index. Use a dedicated development database.

### Searching

The search function fetches rows from `all_files` and performs case-insensitive substring matching in Python. A row matches if the query occurs in its file name or in its HTML text.

HTML occurrence counts use `str.count`: they are substring counts, rather than tokenized whole-word counts. TXT, LOG and CSV text is stored by the loader but is not searched by the current search function.

Results include the file name, full path, type, size, modification time and HTML occurrence count, displayed using Rich.

## Environment and setup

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

The repository contains function excerpts and a schema, rather than a complete command-line application. There is currently no `main.py` or `requirements.txt`, so `python main.py` is not an available run command.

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

## Current scope and next steps

This is a learning project. The checked-in excerpts do not include a complete runner, the highlighting helper or automated tests. A fresh end-to-end execution has not been verified from the repository as it stands.

Useful next improvements include:

- Package the functions into runnable Python modules with a small CLI.
- Add tests for file-name matching, HTML matches, no matches and unreadable files.
- Reject empty search queries explicitly.
- Handle nullable database fields and close cursors reliably.
- Add incremental indexing instead of replacing the whole table.
- Evaluate SQL-side filtering or full-text search for larger collections.

## Contact

Amir Nasr Esfahani  
Email: [amir.mza66@gmail.com](mailto:amir.mza66@gmail.com)
