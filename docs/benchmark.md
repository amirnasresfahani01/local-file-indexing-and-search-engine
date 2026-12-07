# Synthetic search benchmark

Run with Python 3.12:

    python -B -m benchmark_search --files 1000 --repeats 3

The workload creates disposable HTML fixtures, one match per ten files,
and verifies every returned relative path. Timed runs include directory
traversal, HTML parsing, SQLite index construction, query and result
materialization; fixture creation is excluded. A separate traced run
records peak Python allocation, not total process RSS or SQLite native
allocations. No latency target or speedup is claimed. Temporary fixtures
are deleted by the standard library. The benchmark never accepts a
personal directory. Results vary by filesystem, cache and hardware.
CI measures a synthetic workload; it is not a production SLA.
