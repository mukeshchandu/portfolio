# Results

Produced by `benchmark.py` on Python 3.9.6.

## Correctness

- Valid documents matching the stdlib json oracle: **49 / 49**
- Invalid documents correctly rejected with a parse error: **41 / 41**
- Total correctness cases: **90**

## Throughput

Each document is a list of realistic records (ids, strings, nested objects, arrays, unicode). The standard library parser is implemented in C, so it is expected to be faster; the slowdown column reports the honest gap.

| Records | Size (KB) | From-scratch (MB/s) | stdlib (MB/s) | Slowdown |
| ------: | --------: | ------------------: | ------------: | -------: |
| 10 | 1.5 | 2.29 | 195.89 | 85.6x |
| 50 | 8.0 | 2.34 | 214.67 | 91.7x |
| 100 | 16.0 | 2.33 | 219.24 | 93.9x |
| 500 | 83.0 | 2.28 | 191.85 | 84.1x |
| 1000 | 167.1 | 2.30 | 189.24 | 82.2x |
| 2000 | 341.6 | 2.29 | 180.26 | 78.9x |
| 5000 | 865.1 | 2.23 | 174.33 | 78.2x |

Peak from-scratch throughput: **2.34 MB/s**. Average slowdown versus the C stdlib parser: **84.9x**.

## Chart

![Parse time vs document size](parse_time_vs_size.png)
