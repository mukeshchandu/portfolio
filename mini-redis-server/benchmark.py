"""Benchmark the server: throughput (ops/sec) and latency percentiles.

Starts the server in a background thread, then drives it with a configurable
number of concurrent client threads issuing SET and GET commands. Writes a bar
chart and a results.md summary into results/.

Run with:  python3 benchmark.py
"""

import asyncio
import os
import sys
import threading
import time

sys.path.insert(0, "src")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from mini_redis.client import RedisClient
from mini_redis.server import RedisServer

HOST, PORT = "127.0.0.1", 6396
RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")


def _run_server(loop, server):
    asyncio.set_event_loop(loop)
    loop.run_until_complete(server.start())
    loop.run_forever()


def _percentile(sorted_values, pct):
    if not sorted_values:
        return 0.0
    k = (len(sorted_values) - 1) * (pct / 100.0)
    lo = int(k)
    hi = min(lo + 1, len(sorted_values) - 1)
    frac = k - lo
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * frac


def _worker(op, count, key_prefix, latencies_out):
    latencies = []
    with RedisClient(HOST, PORT) as c:
        for i in range(count):
            key = "%s:%d" % (key_prefix, i)
            start = time.perf_counter()
            if op == "SET":
                c.execute("SET", key, "value-%d" % i)
            else:
                c.execute("GET", key)
            latencies.append((time.perf_counter() - start) * 1000.0)
    latencies_out.append(latencies)


def run_phase(op, concurrency, ops_per_client):
    threads = []
    collected = []
    # Pre-populate for GET so keys exist.
    if op == "GET":
        with RedisClient(HOST, PORT) as c:
            for w in range(concurrency):
                for i in range(ops_per_client):
                    c.execute("SET", "w%d:%d" % (w, i), "value-%d" % i)

    start = time.perf_counter()
    for w in range(concurrency):
        t = threading.Thread(
            target=_worker, args=(op, ops_per_client, "w%d" % w, collected)
        )
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    elapsed = time.perf_counter() - start

    all_latencies = sorted(x for sub in collected for x in sub)
    total_ops = len(all_latencies)
    throughput = total_ops / elapsed if elapsed else 0.0
    return {
        "op": op,
        "ops": total_ops,
        "elapsed": elapsed,
        "throughput": throughput,
        "p50": _percentile(all_latencies, 50),
        "p95": _percentile(all_latencies, 95),
        "p99": _percentile(all_latencies, 99),
    }


def main():
    concurrency = 8
    ops_per_client = 5000

    loop = asyncio.new_event_loop()
    server = RedisServer(host=HOST, port=PORT, sweep_interval=0)
    thread = threading.Thread(target=_run_server, args=(loop, server), daemon=True)
    thread.start()
    time.sleep(0.3)

    print("Benchmarking with %d concurrent clients, %d ops each per phase"
          % (concurrency, ops_per_client))
    set_stats = run_phase("SET", concurrency, ops_per_client)
    get_stats = run_phase("GET", concurrency, ops_per_client)

    loop.call_soon_threadsafe(loop.stop)

    os.makedirs(RESULTS_DIR, exist_ok=True)

    # -- chart ------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))

    ops = ["SET", "GET"]
    tputs = [set_stats["throughput"], get_stats["throughput"]]
    bars = ax1.bar(ops, tputs, color=["#4C72B0", "#55A868"])
    ax1.set_title("Throughput (ops/sec), %d concurrent clients" % concurrency)
    ax1.set_ylabel("operations / second")
    for bar, v in zip(bars, tputs):
        ax1.text(bar.get_x() + bar.get_width() / 2, v, "{:,.0f}".format(v),
                 ha="center", va="bottom")

    labels = ["p50", "p95", "p99"]
    set_lat = [set_stats["p50"], set_stats["p95"], set_stats["p99"]]
    get_lat = [get_stats["p50"], get_stats["p95"], get_stats["p99"]]
    x = range(len(labels))
    width = 0.35
    ax2.bar([i - width / 2 for i in x], set_lat, width, label="SET", color="#4C72B0")
    ax2.bar([i + width / 2 for i in x], get_lat, width, label="GET", color="#55A868")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(labels)
    ax2.set_title("Latency percentiles (ms)")
    ax2.set_ylabel("milliseconds")
    ax2.legend()

    fig.suptitle("mini-redis-server benchmark")
    fig.tight_layout()
    chart_path = os.path.join(RESULTS_DIR, "benchmark.png")
    fig.savefig(chart_path, dpi=110)
    print("wrote", chart_path)

    # -- results.md -------------------------------------------------------
    md = []
    md.append("# Benchmark results\n")
    md.append("Measured on macOS, Python %s, loopback TCP.\n"
              % ".".join(map(str, sys.version_info[:3])))
    md.append("Concurrency: %d client threads. Operations per phase: %d.\n"
              % (concurrency, concurrency * ops_per_client))
    md.append("| Operation | Total ops | Time (s) | Throughput (ops/sec) | p50 (ms) | p95 (ms) | p99 (ms) |")
    md.append("| --- | --- | --- | --- | --- | --- | --- |")
    for s in (set_stats, get_stats):
        md.append("| {op} | {ops} | {elapsed:.3f} | {tput:,.0f} | {p50:.3f} | {p95:.3f} | {p99:.3f} |".format(
            op=s["op"], ops=s["ops"], elapsed=s["elapsed"], tput=s["throughput"],
            p50=s["p50"], p95=s["p95"], p99=s["p99"]))
    md.append("\n![Benchmark](benchmark.png)\n")
    with open(os.path.join(RESULTS_DIR, "results.md"), "w") as f:
        f.write("\n".join(md))
    print("wrote", os.path.join(RESULTS_DIR, "results.md"))

    for s in (set_stats, get_stats):
        print("%s: %.0f ops/sec  p50=%.3fms p95=%.3fms p99=%.3fms"
              % (s["op"], s["throughput"], s["p50"], s["p95"], s["p99"]))


if __name__ == "__main__":
    main()
