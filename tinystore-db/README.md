# tinystore-db

A persistent embedded key-value store written in pure Python. It is built the
way real storage engines like LevelDB and RocksDB are built: an append-only
write-ahead log for durability, an in-memory memtable, and immutable on-disk
sorted segment files that are periodically merged by compaction.

## Overview

TinyStore is a small but complete LSM-style storage engine. Every write first
goes to a write-ahead log (WAL) that is flushed and fsynced to disk, so a crash
never loses an acknowledged write. Writes also land in an in-memory memtable.
When the memtable grows past a threshold it is flushed to a new immutable
sorted string table (SSTable) segment on disk, and the WAL is truncated.

Reads check the memtable first, then walk the on-disk segments from newest to
oldest. Each segment carries a sparse index so a lookup uses `bisect` to jump
close to the key and then scans a short run of records instead of reading the
whole file. Deletes are recorded as tombstones. Compaction merges every segment
into one, keeps only the newest value for each key, and drops tombstones and
stale overwrites to reclaim disk space.

The whole engine is standard library only. The one external dependency,
matplotlib, is used only to draw the benchmark chart.

## Features

- Durable writes via an append-only, fsynced write-ahead log.
- In-memory memtable with automatic flush to immutable SSTable segments.
- Crash recovery that replays the WAL on startup and tolerates a torn tail
  record from a mid-write crash.
- Deletes implemented as tombstones, with correct newest-wins read semantics.
- Sparse per-segment index with `bisect`-based lookup to avoid full scans.
- Compaction that merges segments, drops dead keys, and reclaims space.
- Clean `TinyStore` Python API plus a CLI for `put`, `get`, `delete`, `scan`,
  `compact`, and `stats`.
- Unit tests covering roundtrips, tombstones, persistence, crash recovery, and
  compaction correctness.

## Tech stack

- Python 3.9, standard library only for the engine (`json`, `bisect`, `os`,
  `glob`, `threading`).
- `unittest` for the test suite.
- matplotlib for rendering the benchmark chart.

## How to run

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

Use the CLI against a database directory:

```bash
python3 -m tinystore.cli --db ./mydb put name alice
python3 -m tinystore.cli --db ./mydb get name
python3 -m tinystore.cli --db ./mydb delete name
python3 -m tinystore.cli --db ./mydb scan
python3 -m tinystore.cli --db ./mydb compact
python3 -m tinystore.cli --db ./mydb stats
```

Use the Python API directly:

```python
from tinystore import TinyStore

with TinyStore("./mydb") as store:
    store.put("hello", "world")
    print(store.get("hello"))   # "world"
    store.delete("hello")
    print(store.get("hello"))   # None
```

Reproduce the benchmark and regenerate the chart and metrics:

```bash
python3 benchmark.py
```

## Results

The benchmark writes 100,000 unique keys, overwrites 50,000 of them, deletes
20,000, samples 20,000 random reads, then compacts and repeats the reads. All
numbers below were measured on macOS with Python 3.9 and fsync on every write.

![benchmark chart](results/benchmark.png)

- Write throughput: **33,237 ops/sec** across 170,000 mixed writes (5.11 s).
- The workload produced **34 on-disk segments** totaling **8.4 MB**.
- Random reads before compaction: **5,877 ops/sec**, p50 67.4 us, p99 553.6 us.
- Random reads after compaction: **19,969 ops/sec**, p50 49.3 us, p99 92.4 us.
- Compaction collapsed 34 segments into **1 segment** holding **80,000 live
  keys** and cut on-disk size from 8.4 MB to 4.0 MB, reclaiming **52.3%** of the
  space.

Compaction gives roughly a **3.4x** read throughput gain and a **6x** drop in
p99 read latency here, because reads no longer have to consult many overlapping
segments, and it halves the on-disk footprint by discarding stale overwrites
and tombstones. The full breakdown lives in
[results/results.md](results/results.md) and [results/metrics.json](results/metrics.json).

## Project structure

```
tinystore-db/
  tinystore/
    __init__.py       # package exports
    store.py          # WAL, memtable, SSTable segments, compaction, engine API
    cli.py            # put/get/delete/scan/compact/stats command line tool
  tests/
    test_tinystore.py # unittest suite for the storage guarantees
  benchmark.py        # throughput and compaction benchmark, writes results/
  results/
    benchmark.png     # benchmark chart image
    results.md        # human readable metrics
    metrics.json      # machine readable metrics
  requirements.txt
  LICENSE
  README.md
```

## Possible extensions

- Bloom filters per segment to skip segments that cannot contain a key.
- A binary segment format with length-prefixed records instead of JSON lines.
- Leveled compaction (size-tiered levels) instead of a single full merge.
- Block-based compression of segment data.
- A background thread that flushes and compacts without blocking writers.
- Snapshot and iterator isolation for consistent range scans under concurrency.
