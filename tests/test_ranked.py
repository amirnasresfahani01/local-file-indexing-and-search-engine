from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from ranked_search import ranked


class Ranked(TestCase):
    def test_weight_and_literal_terms(self):
        with TemporaryDirectory() as d:
            for name, text in [
                ("alpha.txt", ""),
                ("z.html", "alpha beta"),
                ("b.html", "<script>alpha</script>"),
            ]:
                (Path(d) / name).write_text(text)
            self.assertEqual(ranked(d, "alpha"), ["alpha.txt", "z.html"])
            self.assertEqual(ranked(d, "beta alpha"), ["z.html"])
            self.assertEqual(ranked(d, "alpha OR beta"), [])
            self.assertEqual(ranked(d, "alpha", 1), ["alpha.txt"])
            with self.assertRaises(ValueError):
                ranked(d, " ")
