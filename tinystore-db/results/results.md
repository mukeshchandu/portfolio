# TinyStore Benchmark Results

Measured on macOS with Python 3.9, single process, fsync on every write.

- Keys written: **100000**
- Keys overwritten: **50000**
- Keys deleted: **20000**
- Random reads sampled: **20000**
- Memtable flush limit: **5000** entries

## Write performance

| Metric | Value |
| --- | --- |
| Total write time (put + overwrite + delete) | 5.11 s |
| Write throughput | **33237 ops/sec** |
| Segments created | 34 |

## Read performance

| Stage | Ops/sec | Mean (us) | p50 (us) | p99 (us) |
| --- | --- | --- | --- | --- |
| Before compaction (34 segments) | 5877 | 169.91 | 67.38 | 553.58 |
| After compaction (1 segment) | 19969 | 49.87 | 49.29 | 92.37 |

## Compaction (space reclamation)

| Metric | Before | After |
| --- | --- | --- |
| Segment files | 34 | 1 |
| On-disk size | 8.4 MB | 4.0 MB |
| Live keys | (mixed stale) | 80000 |

Compaction reclaimed **52.3%** of on-disk space by dropping stale overwrites and tombstones.

![benchmark chart](benchmark.png)
