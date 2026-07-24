"""Benchmark the hand written parser against the standard library json module.

For a range of document sizes we measure how long each parser takes and report
throughput in megabytes per second. The standard library parser is written in
C and is expected to be a good deal faster; the point here is to measure the
gap honestly, not to win.

Run:
    python3 benchmark.py

Artifacts are written into results/: a results.md summary and, when matplotlib
is available, a parse-time-vs-size chart.
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.parser import loads  # noqa: E402
from src.serializer import dumps  # noqa: E402
from tests.cases import VALID_CASES, INVALID_CASES  # noqa: E402

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def build_document(record_count):
    """Build a realistic list-of-records JSON document with record_count items."""
    records = []
    for i in range(record_count):
        records.append(
            {
                "id": i,
                "name": "record number {0}".format(i),
                "active": i % 2 == 0,
                "score": i * 1.5,
                "tags": ["alpha", "beta", "gamma"],
                "nested": {"x": i, "y": [i, i + 1, i + 2], "label": "café ❤"},
                "note": None,
            }
        )
    return dumps(records)


def time_parser(parse_fn, text, repeats):
    start = time.perf_counter()
    for _ in range(repeats):
        parse_fn(text)
    elapsed = time.perf_counter() - start
    return elapsed / repeats


def verify_correctness():
    """Confirm every case still behaves before benchmarking."""
    valid_pass = 0
    for text in VALID_CASES:
        if loads(text) == json.loads(text):
            valid_pass += 1
    invalid_pass = 0
    for text, _ in INVALID_CASES:
        try:
            loads(text)
        except Exception:
            invalid_pass += 1
    return valid_pass, len(VALID_CASES), invalid_pass, len(INVALID_CASES)


def main():
    if not os.path.isdir(RESULTS_DIR):
        os.makedirs(RESULTS_DIR)

    valid_pass, valid_total, invalid_pass, invalid_total = verify_correctness()

    sizes = [10, 50, 100, 500, 1000, 2000, 5000]
    rows = []
    for count in sizes:
        text = build_document(count)
        nbytes = len(text.encode("utf-8"))
        repeats = max(3, int(2_000_000 / max(nbytes, 1)))

        mine = time_parser(loads, text, repeats)
        theirs = time_parser(json.loads, text, repeats)

        mine_mbps = (nbytes / 1_000_000) / mine
        theirs_mbps = (nbytes / 1_000_000) / theirs
        rows.append(
            {
                "records": count,
                "bytes": nbytes,
                "mine_ms": mine * 1000,
                "theirs_ms": theirs * 1000,
                "mine_mbps": mine_mbps,
                "theirs_mbps": theirs_mbps,
                "ratio": mine / theirs,
            }
        )
        print(
            "records={0:>5}  bytes={1:>8}  mine={2:7.3f} MB/s  "
            "stdlib={3:8.3f} MB/s  slowdown={4:5.1f}x".format(
                count, nbytes, mine_mbps, theirs_mbps, mine / theirs
            )
        )

    chart_written = write_chart(rows)
    write_report(rows, valid_pass, valid_total, invalid_pass, invalid_total, chart_written)
    print("\nResults written to {0}".format(RESULTS_DIR))


def write_chart(rows):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        return False

    xs = [r["bytes"] / 1000 for r in rows]
    plt.figure(figsize=(8, 5))
    plt.plot(xs, [r["mine_ms"] for r in rows], marker="o", label="from-scratch parser")
    plt.plot(xs, [r["theirs_ms"] for r in rows], marker="s", label="stdlib json (C)")
    plt.xlabel("Document size (KB)")
    plt.ylabel("Parse time (ms)")
    plt.title("JSON parse time vs document size")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    path = os.path.join(RESULTS_DIR, "parse_time_vs_size.png")
    plt.savefig(path, dpi=120)
    plt.close()
    return True


def write_report(rows, valid_pass, valid_total, invalid_pass, invalid_total, chart_written):
    lines = []
    lines.append("# Results")
    lines.append("")
    lines.append("Produced by `benchmark.py` on Python {0}.".format(
        sys.version.split()[0]
    ))
    lines.append("")
    lines.append("## Correctness")
    lines.append("")
    lines.append(
        "- Valid documents matching the stdlib json oracle: "
        "**{0} / {1}**".format(valid_pass, valid_total)
    )
    lines.append(
        "- Invalid documents correctly rejected with a parse error: "
        "**{0} / {1}**".format(invalid_pass, invalid_total)
    )
    lines.append(
        "- Total correctness cases: **{0}**".format(valid_total + invalid_total)
    )
    lines.append("")
    lines.append("## Throughput")
    lines.append("")
    lines.append(
        "Each document is a list of realistic records (ids, strings, nested "
        "objects, arrays, unicode). The standard library parser is implemented "
        "in C, so it is expected to be faster; the slowdown column reports the "
        "honest gap."
    )
    lines.append("")
    lines.append(
        "| Records | Size (KB) | From-scratch (MB/s) | stdlib (MB/s) | Slowdown |"
    )
    lines.append("| ------: | --------: | ------------------: | ------------: | -------: |")
    for r in rows:
        lines.append(
            "| {0} | {1:.1f} | {2:.2f} | {3:.2f} | {4:.1f}x |".format(
                r["records"],
                r["bytes"] / 1000,
                r["mine_mbps"],
                r["theirs_mbps"],
                r["ratio"],
            )
        )
    lines.append("")

    peak_mine = max(r["mine_mbps"] for r in rows)
    avg_ratio = sum(r["ratio"] for r in rows) / len(rows)
    lines.append(
        "Peak from-scratch throughput: **{0:.2f} MB/s**. "
        "Average slowdown versus the C stdlib parser: **{1:.1f}x**.".format(
            peak_mine, avg_ratio
        )
    )
    lines.append("")
    if chart_written:
        lines.append("## Chart")
        lines.append("")
        lines.append("![Parse time vs document size](parse_time_vs_size.png)")
        lines.append("")

    with open(os.path.join(RESULTS_DIR, "results.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


if __name__ == "__main__":
    main()
