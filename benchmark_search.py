"""Measure end-to-end search on disposable synthetic HTML files."""
import argparse
import json
import platform
import sqlite3
import statistics
import tempfile
import time
import tracemalloc
from pathlib import Path
from search_files import search


def benchmark(count=1000, repeats=3):
    if type(count) is not int or count < 10 or type(repeats) is not int or repeats < 1:
        raise ValueError("Require at least ten files and one repeat")
    with tempfile.TemporaryDirectory(prefix="synthetic-search-") as directory:
        root = Path(directory)
        expected = []
        for i in range(count):
            name = f"document-{i:08d}.html"
            match = i % 10 == 0
            (root / name).write_text("<p>" + ("benchmark-token" if match else "ordinary text") + "</p>", encoding="utf-8")
            if match:
                expected.append(name)
        elapsed = []
        for _ in range(repeats):
            start = time.perf_counter()
            actual = list(search(root, "benchmark-token", count))
            elapsed.append(time.perf_counter() - start)
            if actual != expected:
                raise RuntimeError("Search correctness check failed")
        tracemalloc.start()
        try:
            actual = list(search(root, "benchmark-token", count))
            _, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        if actual != expected:
            raise RuntimeError("Memory-run correctness check failed")
        median = statistics.median(elapsed)
        return dict(data_kind="synthetic_only", files=count, matches=len(expected),
                    repeats=repeats, elapsed_seconds=elapsed, median_seconds=median,
                    files_per_second=count/median, python_peak_bytes=peak,
                    python=platform.python_version(), os=platform.system(),
                    machine=platform.machine(), sqlite=sqlite3.sqlite_version)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", type=int, default=1000)
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    print(json.dumps(benchmark(args.files, args.repeats), indent=2))
