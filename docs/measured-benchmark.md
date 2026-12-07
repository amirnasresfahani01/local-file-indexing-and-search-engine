# Measured synthetic search benchmark

![Measured search performance](../assets/search-benchmark.svg)

[Successful CI run](https://github.com/amirnasresfahani01/local-file-indexing-and-search-engine/actions/runs/47945219684), source revision `955a8af8691d6b52f2991512405d9ceae5cb25f1`, 2026-12-07 UTC. Each environment searched 1,000 generated HTML files, verifying all 100 expected paths in three timed runs and a separate allocation-traced run.

| Metric | Ubuntu | Windows |
| --- | ---: | ---: |
| Median milliseconds | 127.25 | 406.28 |
| Files per second | 7858.62 | 2461.35 |
| Peak traced Python bytes | 1129813 | 1134916 |
| Python | 3.12.16 | 3.12.10 |
| SQLite | 3.46.1 | 3.49.1 |

[Recorded measurements](search-benchmark.json) preserve the three timings and environment versions. See [methodology](benchmark.md) for reproduction. These hosted environments differ in hardware, software and filesystem; their measured latencies do not establish an operating-system performance ranking. Python traced allocation excludes native SQLite allocations and total RSS. Fixture creation is excluded from timing. No personal files were used.
