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
