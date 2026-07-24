"""Benchmark TinyStore write throughput, read latency and compaction.

Workload:

1. write N unique keys (measures bulk write throughput),
2. overwrite half of them and delete a fifth (creates stale records and
   tombstones spread across many immutable segments),
3. sample random reads before compaction,
4. compact all segments into one and sample the same reads again.

Compaction's headline win here is space reclamation: stale overwrites and
tombstones are dropped, shrinking the on-disk footprint and segment count.
The script writes a two panel bar chart plus machine readable metrics into
results/.
"""

import json
import os
import random
import shutil
import statistics
import tempfile
import time

import matplotlib
matplotlib.use("Agg")  # headless backend, must precede pyplot import
import matplotlib.pyplot as plt

from tinystore import TinyStore

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
N_KEYS = 100_000
N_OVERWRITE = 50_000
N_DELETE = 20_000
N_READS = 20_000
MEMTABLE_LIMIT = 5_000  # forces many segment flushes for a realistic LSM shape


def disk_bytes(store):
    total = 0
    for segment in store._segments:  # segment data files only
        total += os.path.getsize(segment["data"])
    return total


def measure_writes(store, keys, values):
    start = time.perf_counter()
    for key, value in zip(keys, values):
        store.put(key, value)
    elapsed = time.perf_counter() - start
    return elapsed, len(keys) / elapsed


def measure_reads(store, sample_keys):
    latencies = []
    start = time.perf_counter()
    for key in sample_keys:
        t0 = time.perf_counter()
        store.get(key)
        latencies.append((time.perf_counter() - t0) * 1e6)  # microseconds
    total = time.perf_counter() - start
    latencies.sort()
    return {
        "reads": len(sample_keys),
        "ops_per_sec": len(sample_keys) / total,
        "mean_us": statistics.mean(latencies),
        "p50_us": latencies[len(latencies) // 2],
        "p99_us": latencies[int(len(latencies) * 0.99)],
    }


def make_chart(metrics, path):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))

    # Panel 1: throughput comparison.
    labels = ["write", "read"]
    values = [metrics["write"]["ops_per_sec"],
              metrics["read_before_compaction"]["ops_per_sec"]]
    bars = ax1.bar(labels, values, color=["#4c72b0", "#dd8452"])
    ax1.set_ylabel("operations / second")
    ax1.set_title("Throughput: write vs random read")
    for bar, value in zip(bars, values):
        ax1.text(bar.get_x() + bar.get_width() / 2, value,
                 "%.0f" % value, ha="center", va="bottom", fontsize=9)

    # Panel 2: on-disk size and segment count before vs after compaction.
    before_mb = metrics["disk_bytes_before"] / 1e6
    after_mb = metrics["disk_bytes_after"] / 1e6
    bars2 = ax2.bar(
        ["before\n(%d segments)" % metrics["segments_before"],
         "after\n(%d segment)" % metrics["segments_after"]],
        [before_mb, after_mb],
        color=["#dd8452", "#55a868"],
    )
    ax2.set_ylabel("on-disk segment size (MB)")
    ax2.set_title("Space reclaimed by compaction")
    for bar, value in zip(bars2, [before_mb, after_mb]):
        ax2.text(bar.get_x() + bar.get_width() / 2, value,
                 "%.1f MB" % value, ha="center", va="bottom", fontsize=9)

    fig.suptitle("TinyStore benchmark (%d keys)" % metrics["n_keys"], fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(path, dpi=110)
    plt.close(fig)


def write_results_md(metrics, chart_name, path):
    lines = [
        "# TinyStore Benchmark Results",
        "",
        "Measured on macOS with Python 3.9, single process, fsync on every write.",
        "",
        "- Keys written: **%d**" % metrics["n_keys"],
        "- Keys overwritten: **%d**" % metrics["n_overwrite"],
        "- Keys deleted: **%d**" % metrics["n_delete"],
        "- Random reads sampled: **%d**" % metrics["n_reads"],
        "- Memtable flush limit: **%d** entries" % metrics["memtable_limit"],
        "",
        "## Write performance",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        "| Total write time (put + overwrite + delete) | %.2f s |" % metrics["write"]["seconds"],
        "| Write throughput | **%.0f ops/sec** |" % metrics["write"]["ops_per_sec"],
        "| Segments created | %d |" % metrics["segments_before"],
        "",
        "## Read performance",
        "",
        "| Stage | Ops/sec | Mean (us) | p50 (us) | p99 (us) |",
        "| --- | --- | --- | --- | --- |",
        "| Before compaction (%d segments) | %.0f | %.2f | %.2f | %.2f |" % (
            metrics["segments_before"],
            metrics["read_before_compaction"]["ops_per_sec"],
            metrics["read_before_compaction"]["mean_us"],
            metrics["read_before_compaction"]["p50_us"],
            metrics["read_before_compaction"]["p99_us"],
        ),
        "| After compaction (1 segment) | %.0f | %.2f | %.2f | %.2f |" % (
            metrics["read_after_compaction"]["ops_per_sec"],
            metrics["read_after_compaction"]["mean_us"],
            metrics["read_after_compaction"]["p50_us"],
            metrics["read_after_compaction"]["p99_us"],
        ),
        "",
        "## Compaction (space reclamation)",
        "",
        "| Metric | Before | After |",
        "| --- | --- | --- |",
        "| Segment files | %d | %d |" % (metrics["segments_before"], metrics["segments_after"]),
        "| On-disk size | %.1f MB | %.1f MB |" % (
            metrics["disk_bytes_before"] / 1e6, metrics["disk_bytes_after"] / 1e6),
        "| Live keys | (mixed stale) | %d |" % metrics["live_keys_after"],
        "",
        "Compaction reclaimed **%.1f%%** of on-disk space by dropping stale "
        "overwrites and tombstones." % metrics["space_reclaimed_pct"],
        "",
        "![benchmark chart](%s)" % chart_name,
        "",
    ]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    db_dir = tempfile.mkdtemp(prefix="tinystore-bench-")
    try:
        random.seed(42)
        keys = ["key-%08d" % i for i in range(N_KEYS)]
        values = ["value-%08d-payload" % i for i in range(N_KEYS)]

        store = TinyStore(db_dir, memtable_limit=MEMTABLE_LIMIT)

        # Phase 1: bulk write of unique keys.
        # Phases 2 and 3 (overwrite + delete) are timed together with phase 1
        # so the throughput figure reflects a realistic mixed write workload.
        start = time.perf_counter()
        for key, value in zip(keys, values):
            store.put(key, value)
        for i in range(N_OVERWRITE):
            store.put(keys[i], "value-%08d-v2" % i)
        for i in range(N_KEYS - N_DELETE, N_KEYS):
            store.delete(keys[i])
        write_seconds = time.perf_counter() - start
        total_writes = N_KEYS + N_OVERWRITE + N_DELETE
        write_ops = total_writes / write_seconds

        segments_before = store.stats()["segments"]
        disk_before = disk_bytes(store)

        # Sample reads over keys that were NOT deleted.
        live_key_pool = keys[: N_KEYS - N_DELETE]
        sample_keys = [random.choice(live_key_pool) for _ in range(N_READS)]
        read_before = measure_reads(store, sample_keys)

        live_after = store.compact()
        segments_after = store.stats()["segments"]
        disk_after = disk_bytes(store)
        read_after = measure_reads(store, sample_keys)

        store.close()

        metrics = {
            "n_keys": N_KEYS,
            "n_overwrite": N_OVERWRITE,
            "n_delete": N_DELETE,
            "n_reads": N_READS,
            "memtable_limit": MEMTABLE_LIMIT,
            "write": {
                "seconds": write_seconds,
                "total_writes": total_writes,
                "ops_per_sec": write_ops,
            },
            "read_before_compaction": read_before,
            "read_after_compaction": read_after,
            "segments_before": segments_before,
            "segments_after": segments_after,
            "disk_bytes_before": disk_before,
            "disk_bytes_after": disk_after,
            "live_keys_after": live_after,
            "space_reclaimed_pct": (disk_before - disk_after) / disk_before * 100.0,
        }

        chart_name = "benchmark.png"
        make_chart(metrics, os.path.join(RESULTS_DIR, chart_name))
        write_results_md(metrics, chart_name, os.path.join(RESULTS_DIR, "results.md"))
        with open(os.path.join(RESULTS_DIR, "metrics.json"), "w", encoding="utf-8") as handle:
            json.dump(metrics, handle, indent=2)

        print("Write throughput: %.0f ops/sec (%.2fs for %d writes)" % (
            write_ops, write_seconds, total_writes))
        print("Segments before compaction: %d (%.1f MB)" % (
            segments_before, disk_before / 1e6))
        print("Read (pre-compact):  %.0f ops/sec, p50 %.2f us, p99 %.2f us" % (
            read_before["ops_per_sec"], read_before["p50_us"], read_before["p99_us"]))
        print("Segments after compaction:  %d (%.1f MB), %d live keys" % (
            segments_after, disk_after / 1e6, live_after))
        print("Read (post-compact): %.0f ops/sec, p50 %.2f us, p99 %.2f us" % (
            read_after["ops_per_sec"], read_after["p50_us"], read_after["p99_us"]))
        print("Space reclaimed by compaction: %.1f%%" % metrics["space_reclaimed_pct"])
        print("Artifacts written to %s" % RESULTS_DIR)
    finally:
        shutil.rmtree(db_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
