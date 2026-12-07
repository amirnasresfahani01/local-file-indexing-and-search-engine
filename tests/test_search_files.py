from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from search_files import search


class SearchTests(unittest.TestCase):
    def test_name_and_html_text_search(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Invoice.txt").write_text("nothing", encoding="utf-8")
            (root / "archive.htm").write_text("<p>INVOICE</p>", encoding="utf-8")
            (root / "plain.txt").write_text("invoice", encoding="utf-8")
            self.assertEqual(list(search(root, "invoice", 10)), ["Invoice.txt", "archive.htm"])
            self.assertEqual(list(search(root, "invoice", 1)), ["Invoice.txt"])

    def test_query_is_literal(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "notes.html").write_text("<p>50% complete</p>", encoding="utf-8")
            self.assertEqual(list(search(root, "%", 10)), ["notes.html"])
            self.assertEqual(list(search(root, "' OR 1=1", 10)), [])

    def test_invalid_api_arguments(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for path, query, limit in [(root, " ", 10), (root, "x", 0), (root, "x", -1), (root / "missing", "x", 10)]:
                with self.subTest(path=path, query=query, limit=limit):
                    with self.assertRaises(ValueError):
                        list(search(path, query, limit))

    def test_string_path_and_trimmed_query(self):
        with TemporaryDirectory() as directory:
            (Path(directory) / "invoice.txt").write_text("", encoding="utf-8")
            self.assertEqual(list(search(directory, " invoice ", 1)), ["invoice.txt"])
