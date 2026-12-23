from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from search_files import MAX_HTML_BYTES, search


class SearchTests(unittest.TestCase):
    def test_ignore_script_and_style_but_keep_adjacent_text(self):
        with TemporaryDirectory() as directory:
            page = Path(directory) / "page.html"
            page.write_text("<STYLE>.hiddenrule{}</STYLE><script>hiddenvar</script>Visible",
                            encoding="utf-8")
            self.assertEqual(list(search(directory, "hidden", 10)), [])
            self.assertEqual(list(search(directory, "visible", 10)), ["page.html"])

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

    def test_nested_paths_and_deterministic_limit(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("z", "a"):
                (root / name).mkdir()
                (root / name / "invoice.html").write_text("<p>invoice</p>", encoding="utf-8")
            self.assertEqual(list(search(root, "invoice", 10)),
                             ["a/invoice.html", "z/invoice.html"])
            self.assertEqual(list(search(root, "invoice", 1)), ["a/invoice.html"])

    def test_unicode_casefold_and_html_entities(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Straße.txt").write_text("", encoding="utf-8")
            (root / "entity.HTML").write_text("<p>Caf&eacute; &amp; tea</p>", encoding="utf-8")
            self.assertEqual(list(search(root, "STRASSE", 10)), ["Straße.txt"])
            self.assertEqual(list(search(root, "CAFÉ & TEA", 10)), ["entity.HTML"])

    def test_html_size_boundary(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            marker = b"<p>needle</p>"
            content = marker + b" " * (MAX_HTML_BYTES - len(marker))
            (root / "at-limit.html").write_bytes(content)
            (root / "over-limit.html").write_bytes(content + b" ")
            self.assertEqual(list(search(root, "needle", 10)), ["at-limit.html"])
            self.assertEqual(list(search(root, "over-limit", 10)), ["over-limit.html"])

    def test_invalid_utf8_does_not_abort_search(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "damaged.html").write_bytes(b"<p>needle\xff</p>")
            self.assertEqual(list(search(root, "needle", 10)), ["damaged.html"])

    def test_unreadable_html_preserves_filename_match(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "needle.html").write_text("<p>hidden</p>", encoding="utf-8")
            with patch("search_files.html_text", side_effect=PermissionError("fixture")):
                self.assertEqual(list(search(root, "needle", 10)), ["needle.html"])
                self.assertEqual(list(search(root, "hidden", 10)), [])

    def test_symlinks_do_not_index_outside_files(self):
        with TemporaryDirectory() as directory, TemporaryDirectory() as external:
            root = Path(directory)
            outside = Path(external)
            target = outside / "needle.html"
            target.write_text("<p>needle</p>", encoding="utf-8")
            try:
                (root / "needle-link.html").symlink_to(target)
                (root / "linked-directory").symlink_to(outside, target_is_directory=True)
            except (OSError, NotImplementedError) as exc:
                self.skipTest("Symlinks unavailable in this environment: " + str(exc))
            (root / "local.html").write_text("<p>needle</p>", encoding="utf-8")
            self.assertEqual(list(search(root, "needle", 10)), ["local.html"])
