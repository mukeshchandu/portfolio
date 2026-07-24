"""End-to-end tests: start the asyncio server in a thread and use the client."""

import asyncio
import os
import sys
import threading
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from mini_redis.client import ClientError, RedisClient
from mini_redis.server import RedisServer

HOST = "127.0.0.1"
PORT = 6399


def _run_server(loop, server):
    asyncio.set_event_loop(loop)
    loop.run_until_complete(server.start())
    loop.run_forever()


class ServerFixture:
    def __enter__(self):
        self.loop = asyncio.new_event_loop()
        self.server = RedisServer(host=HOST, port=PORT, sweep_interval=0.2)
        self.thread = threading.Thread(
            target=_run_server, args=(self.loop, self.server), daemon=True
        )
        self.thread.start()
        time.sleep(0.3)
        return self

    def __exit__(self, *exc):
        fut = asyncio.run_coroutine_threadsafe(self.server.stop(), self.loop)
        try:
            fut.result(timeout=2.0)
        except Exception:
            pass
        self.loop.call_soon_threadsafe(self.loop.stop)
        self.thread.join(timeout=2.0)
        self.loop.close()


def test_end_to_end():
    with ServerFixture():
        with RedisClient(HOST, PORT) as c:
            assert c.execute("PING") == "PONG"
            assert c.execute("SET", "k", "v") == "OK"
            assert c.execute("GET", "k") == "v"
            assert c.execute("INCR", "n") == 1
            assert c.execute("INCR", "n") == 2
            assert c.execute("RPUSH", "l", "a", "b", "c") == 3
            assert c.execute("LRANGE", "l", "0", "-1") == ["a", "b", "c"]
            assert c.execute("TYPE", "l") == "list"
            assert c.execute("DEL", "k") == 1
            assert c.execute("GET", "k") is None


def test_concurrent_clients():
    with ServerFixture():
        results = []

        def worker(idx):
            with RedisClient(HOST, PORT) as c:
                for i in range(200):
                    key = "c%d:%d" % (idx, i)
                    c.execute("SET", key, str(i))
                    assert c.execute("GET", key) == str(i)
                results.append(idx)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert len(results) == 6


def test_error_reply_raises():
    with ServerFixture():
        with RedisClient(HOST, PORT) as c:
            c.execute("RPUSH", "l", "x")
            raised = False
            try:
                c.execute("GET", "l")
            except ClientError:
                raised = True
            assert raised


def test_active_expiry_sweep():
    with ServerFixture():
        with RedisClient(HOST, PORT) as c:
            c.execute("SET", "temp", "v", "PX", "100")
            assert c.execute("GET", "temp") == "v"
            time.sleep(0.5)
            assert c.execute("GET", "temp") is None
