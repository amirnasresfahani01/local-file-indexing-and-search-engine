# Original MySQL version

Background on the first version of this project. It is separate from the current [SQLite implementation](../README.md).

## Historical MySQL workflow

The original MySQL example demonstrates the following workflow. It is separate from the current standalone SQLite command above:

1. Walk through a local directory and its subdirectories.
2. Collect each file's name, path, extension, size and modification time.
3. Extract text from HTML with BeautifulSoup; read plain text from `.txt`, `.log` and `.csv` files.
4. Store the collected data in a MySQL table.
5. Search file names and HTML contents, then display matching files in a Rich terminal table.

## Historical source files

The original functions, schema and screenshots are in [`legacy/mysql_version/`](../legacy/mysql_version/). Imports and a placeholder `highlight_text` helper were added in December 2026; the function bodies are unchanged:

| File | Contents |
| --- | --- |
| [`load_files.py`](../legacy/mysql_version/load_files.py) | `insert_files_into_table(directory, connection)`: directory traversal, text extraction and database inserts |
| [`search_index.py`](../legacy/mysql_version/search_index.py) | `search_word_in_directory(connection, target_word)`: matching and terminal results |
| [`schema.sql`](../legacy/mysql_version/schema.sql) | MySQL schema for database `search1` and table `all_files` |
| [`screenshots/`](../legacy/mysql_version/screenshots/) | Screenshots of example searches |

Review the two source files above for the historical MySQL implementation. For the current standalone implementation, start with [`search_files.py`](../search_files.py) and the [benchmark methodology](benchmark.md).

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

1. Review `legacy/mysql_version/schema.sql` and import it into a dedicated MySQL development environment. The dump creates and selects `search1` and drops and recreates `all_files`.
2. From `legacy/mysql_version/`, import `insert_files_into_table` from `load_files` and `search_word_in_directory` from `search_index`.
3. Create a MySQL connection to `search1` using your own local credentials.
4. Call `insert_files_into_table(directory, connection)` on a small test directory, then `search_word_in_directory(connection, target_word)`.
5. Close the connection when finished.

The original `highlight_text` helper was not kept. The placeholder returns the file name unchanged, so matches are listed without highlighting.

Do not commit database credentials or personal documents used for testing.
