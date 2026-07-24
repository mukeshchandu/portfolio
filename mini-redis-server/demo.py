"""Scripted demo that starts the server and drives it with the bundled client.

Run with:  python3 demo.py
"""

import asyncio
import sys
import threading

sys.path.insert(0, "src")

from mini_redis.client import RedisClient
from mini_redis.server import RedisServer

HOST, PORT = "127.0.0.1", 6395


def _run_server(loop, server):
    asyncio.set_event_loop(loop)
    loop.run_until_complete(server.start())
    loop.run_forever()


def main():
    loop = asyncio.new_event_loop()
    server = RedisServer(host=HOST, port=PORT, sweep_interval=0.5)
    thread = threading.Thread(target=_run_server, args=(loop, server), daemon=True)
    thread.start()

    import time
    time.sleep(0.3)

    with RedisClient(HOST, PORT) as c:
        print("PING          ->", c.execute("PING"))
        print("SET name      ->", c.execute("SET", "name", "chandu"))
        print("GET name      ->", c.execute("GET", "name"))
        print("APPEND name   ->", c.execute("APPEND", "name", "!"))
        print("GET name      ->", c.execute("GET", "name"))
        print("SET n 10      ->", c.execute("SET", "n", "10"))
        print("INCR n        ->", c.execute("INCR", "n"))
        print("INCRBY n 5    ->", c.execute("INCRBY", "n", "5"))
        print("DECR n        ->", c.execute("DECR", "n"))
        print("SET t v EX 100->", c.execute("SET", "t", "v", "EX", "100"))
        print("TTL t         ->", c.execute("TTL", "t"))
        print("RPUSH list    ->", c.execute("RPUSH", "mylist", "a", "b", "c"))
        print("LPUSH list    ->", c.execute("LPUSH", "mylist", "z"))
        print("LRANGE list   ->", c.execute("LRANGE", "mylist", "0", "-1"))
        print("LLEN list     ->", c.execute("LLEN", "mylist"))
        print("LPOP list     ->", c.execute("LPOP", "mylist"))
        print("RPOP list     ->", c.execute("RPOP", "mylist"))
        print("TYPE mylist   ->", c.execute("TYPE", "mylist"))
        print("TYPE name     ->", c.execute("TYPE", "name"))
        print("KEYS *        ->", c.execute("KEYS", "*"))
        print("EXISTS name   ->", c.execute("EXISTS", "name"))
        print("DEL name      ->", c.execute("DEL", "name"))
        print("EXISTS name   ->", c.execute("EXISTS", "name"))
        print("FLUSHALL      ->", c.execute("FLUSHALL"))
        print("KEYS *        ->", c.execute("KEYS", "*"))

    fut = asyncio.run_coroutine_threadsafe(server.stop(), loop)
    try:
        fut.result(timeout=2.0)
    except Exception:
        pass
    loop.call_soon_threadsafe(loop.stop)
    thread.join(timeout=2.0)


if __name__ == "__main__":
    main()
