"""Search local names and HTML text with a temporary in-memory SQLite index."""
import argparse
from html.parser import HTMLParser
import os
from pathlib import Path
import sqlite3

MAX_HTML_BYTES = 1024 * 1024


class HTMLText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        if not self.cdata_elem:
            self.parts.append(data)


def html_text(path):
    if path.suffix.casefold() not in {".html", ".htm"}:
        return ""
    with path.open("rb") as source:
        data = source.read(MAX_HTML_BYTES + 1)
    if len(data) > MAX_HTML_BYTES:
        return ""
    parser = HTMLText()
    parser.feed(data.decode("utf-8", errors="replace"))
    parser.close()
    return " ".join(parser.parts)


def search(root, query, limit):
    root = Path(root)
    query = query.strip()
    if not root.is_dir() or not query or limit < 1:
        raise ValueError("Provide a directory, a nonblank query, and a positive limit")
    def entries():
        for directory, subdirectories, filenames in os.walk(root, followlinks=False):
            subdirectories[:] = [
                name for name in subdirectories if not (Path(directory) / name).is_junction()
            ]
            for name in filenames:
                path = Path(directory) / name
                if path.is_symlink() or not path.is_file():
                    continue
                try:
                    content = html_text(path)
                except OSError:
                    content = ""
                yield path.relative_to(root).as_posix(), name.casefold(), content.casefold()

    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("CREATE TABLE files (path TEXT, name TEXT, html TEXT)")
        connection.executemany("INSERT INTO files VALUES (?, ?, ?)", entries())
        term = query.casefold()
        for (path,) in connection.execute(
            "SELECT path FROM files WHERE instr(name, ?) OR instr(html, ?) ORDER BY path LIMIT ?",
            (term, term, limit),
        ):
            yield path
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("query")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    if not args.directory.is_dir() or not args.query.strip() or args.limit < 1:
        parser.error("Provide a directory, a nonblank query, and a positive limit")
    for path in search(args.directory, args.query.strip(), args.limit):
        print(path)


if __name__ == "__main__":
    main()
