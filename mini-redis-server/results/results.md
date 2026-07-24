# Benchmark results

Measured on macOS, Python 3.9.6, loopback TCP.

Concurrency: 8 client threads. Operations per phase: 40000.

| Operation | Total ops | Time (s) | Throughput (ops/sec) | p50 (ms) | p95 (ms) | p99 (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| SET | 40000 | 1.667 | 23,999 | 0.316 | 0.473 | 0.605 |
| GET | 40000 | 1.639 | 24,412 | 0.311 | 0.467 | 0.599 |

![Benchmark](benchmark.png)
