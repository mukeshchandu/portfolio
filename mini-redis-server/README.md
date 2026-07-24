# mini-redis-server

An in-memory key-value server that speaks the Redis RESP wire protocol, built
with Python's `asyncio`. It handles many concurrent clients over TCP, supports a
useful subset of Redis string and list commands, and enforces key expiry. The
project ships with its own lightweight RESP client so you can talk to the server
without installing `redis-cli` or `redis-py`.

## Overview

Redis clients and servers communicate using RESP (REdis Serialization Protocol),
a simple text based framing over TCP. This project implements the RESP2 subset
end to end: a parser, a serializer, an asyncio TCP server with a command
dispatcher, an in-memory store with passive and active expiry, and a socket
client. Because it speaks real RESP, a raw client that sends properly framed
RESP arrays gets correct RESP replies back.

The goal is a compact, readable reference implementation that demonstrates
protocol parsing, async networking, and clean command handling rather than a
drop-in Redis replacement.

## Features

Supported commands:

- Connection: `PING`, `ECHO`
- Strings: `SET` (with `EX` seconds, `PX` milliseconds, `NX`, `XX`), `GET`,
  `APPEND`, `INCR`, `DECR`, `INCRBY`
- Keys: `DEL`, `EXISTS`, `EXPIRE`, `TTL`, `KEYS` (glob patterns), `TYPE`,
  `FLUSHALL`
- Lists: `LPUSH`, `RPUSH`, `LRANGE`, `LLEN`, `LPOP`, `RPOP`

Other capabilities:

- Concurrent clients handled with a single asyncio event loop
- Passive expiry (an expired key is treated as absent on any access) plus an
  optional periodic active-expiry sweep
- Incremental RESP parser that correctly handles partial reads and multiple
  pipelined commands in one buffer
- A bundled Python client that speaks RESP over a raw socket

## Tech stack

- Python 3.9, standard library only for the server and client (`asyncio`,
  `socket`, `fnmatch`)
- `pytest` for the test suite
- `matplotlib` for the benchmark chart

## How to run

Start the server (defaults to `127.0.0.1:6380`):

```bash
python3 -m mini_redis.server --host 127.0.0.1 --port 6380
# from the src/ directory, or with src on PYTHONPATH:
PYTHONPATH=src python3 -m mini_redis.server
```

Talk to it from the bundled client in a Python shell:

```python
import sys; sys.path.insert(0, "src")
from mini_redis.client import RedisClient

with RedisClient("127.0.0.1", 6380) as c:
    print(c.execute("SET", "greeting", "hello"))   # OK
    print(c.execute("GET", "greeting"))            # hello
    print(c.execute("RPUSH", "nums", "1", "2"))    # 2
    print(c.execute("LRANGE", "nums", "0", "-1"))  # ['1', '2']
```

Or run the scripted demo, which starts a server in-process and exercises every
command:

```bash
python3 demo.py
```

Run the tests:

```bash
python3 -m pytest tests/ -q
```

## The RESP protocol

RESP frames every value with a one byte type prefix followed by `\r\n`
terminators. The types used here are:

- `+` simple string, for example `+OK\r\n`
- `-` error, for example `-ERR unknown command\r\n`
- `:` integer, for example `:42\r\n`
- `$` bulk string with a length prefix, for example `$5\r\nhello\r\n`; a length
  of `-1` (`$-1\r\n`) is the null bulk string
- `*` array with a count prefix, for example `*2\r\n$3\r\nGET\r\n$3\r\nkey\r\n`

Clients send commands as an array of bulk strings. `SET key value` goes on the
wire as:

```
*3\r\n$3\r\nSET\r\n$3\r\nkey\r\n$5\r\nvalue\r\n
```

The server replies with the RESP type appropriate to the command: `+OK` for a
successful `SET`, a bulk string or null for `GET`, an integer for `INCR` or
`LLEN`, and an array for `LRANGE` or `KEYS`. The parser in `protocol.py` is
incremental, so it works correctly whether a command arrives in one packet or is
split across several socket reads.

## Results

Benchmark driven by 8 concurrent client threads issuing 40,000 SET and 40,000
GET operations over loopback TCP on macOS with Python 3.9.6.

| Operation | Total ops | Throughput (ops/sec) | p50 (ms) | p95 (ms) | p99 (ms) |
| --- | --- | --- | --- | --- | --- |
| SET | 40,000 | 23,999 | 0.316 | 0.473 | 0.605 |
| GET | 40,000 | 24,412 | 0.311 | 0.467 | 0.599 |

![Benchmark](results/benchmark.png)

Reproduce with:

```bash
python3 benchmark.py
```

Numbers vary by machine; the values above are a real run recorded in
[`results/results.md`](results/results.md).

## Project structure

```
mini-redis-server/
├── src/mini_redis/
│   ├── __init__.py      package exports
│   ├── protocol.py      RESP parser and serializer
│   ├── store.py         in-memory store with expiry
│   ├── commands.py      command dispatch table
│   ├── server.py        asyncio TCP server
│   └── client.py        RESP socket client
├── tests/
│   ├── test_protocol.py RESP round-trip tests
│   ├── test_commands.py command behavior tests
│   └── test_server.py   end-to-end server tests
├── demo.py              scripted end-to-end demo
├── benchmark.py         throughput and latency benchmark
├── results/             benchmark chart and numbers
├── requirements.txt
├── LICENSE
└── README.md
```

## Extensions

Natural next steps for anyone building on this:

- More data types: hashes (`HSET`/`HGET`), sets (`SADD`/`SMEMBERS`), sorted sets
- Blocking list operations (`BLPOP`), pub/sub, and transactions (`MULTI`/`EXEC`)
- RESP3 support and inline command parsing
- Persistence through an append-only file or periodic snapshots
- Key eviction policies once a memory ceiling is reached
- A configurable maximum connection count and per-connection timeouts
