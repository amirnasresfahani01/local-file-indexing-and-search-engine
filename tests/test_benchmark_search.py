import unittest
from benchmark_search import benchmark


class SearchBenchmarkTests(unittest.TestCase):
    def test_synthetic_correctness(self):
        r = benchmark(21, 2)
        self.assertEqual(r["matches"], 3)
        self.assertEqual(len(r["elapsed_seconds"]), 2)
        self.assertGreater(r["median_seconds"], 0)
        self.assertGreater(r["python_peak_bytes"], 0)
        self.assertEqual(r["data_kind"], "synthetic_only")

    def test_invalid_parameters(self):
        for count, repeats in ((0, 1), (10, 0), (True, 1)):
            with self.assertRaises(ValueError):
                benchmark(count, repeats)
