import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from mini_redis import commands
from mini_redis.protocol import Error, SimpleString
from mini_redis.store import Store


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def run(store, *args):
    return commands.execute(store, list(args))


def test_ping():
    store = Store()
    assert run(store, "PING") == SimpleString("PONG")
    assert run(store, "PING", "hey") == "hey"


def test_echo():
    store = Store()
    assert run(store, "ECHO", "value") == "value"


def test_set_get():
    store = Store()
    assert run(store, "SET", "k", b"v") == SimpleString("OK")
    assert run(store, "GET", "k") == b"v"
    assert run(store, "GET", "missing") is None


def test_set_nx_xx():
    store = Store()
    assert run(store, "SET", "k", b"v", "NX") == SimpleString("OK")
    assert run(store, "SET", "k", b"v2", "NX") is None
    assert run(store, "GET", "k") == b"v"
    assert run(store, "SET", "k", b"v3", "XX") == SimpleString("OK")
    assert run(store, "SET", "new", b"x", "XX") is None


def test_del_exists():
    store = Store()
    run(store, "SET", "a", "1")
    run(store, "SET", "b", "2")
    assert run(store, "EXISTS", "a", "b", "c") == 2
    assert run(store, "DEL", "a", "b", "c") == 2
    assert run(store, "EXISTS", "a") == 0


def test_incr_on_nonexistent_is_one():
    store = Store()
    assert run(store, "INCR", "counter") == 1
    assert run(store, "INCR", "counter") == 2
    assert run(store, "INCRBY", "counter", "10") == 12
    assert run(store, "DECR", "counter") == 11


def test_incr_on_non_integer_errors():
    store = Store()
    run(store, "SET", "k", "abc")
    result = run(store, "INCR", "k")
    assert isinstance(result, Error)


def test_append():
    store = Store()
    assert run(store, "APPEND", "k", "foo") == 3
    assert run(store, "APPEND", "k", "bar") == 6
    assert run(store, "GET", "k") == b"foobar"


def test_expire_ttl():
    clock = FakeClock()
    store = Store(clock=clock)
    run(store, "SET", "k", "v")
    assert run(store, "TTL", "k") == -1
    assert run(store, "EXPIRE", "k", "100") == 1
    assert run(store, "TTL", "k") == 100
    clock.now += 101
    assert run(store, "GET", "k") is None
    assert run(store, "TTL", "k") == -2


def test_set_ex_px():
    clock = FakeClock()
    store = Store(clock=clock)
    run(store, "SET", "k", "v", "EX", "50")
    assert run(store, "TTL", "k") == 50
    run(store, "SET", "j", "v", "PX", "5000")
    assert run(store, "TTL", "j") == 5


def test_list_push_range_pop():
    store = Store()
    assert run(store, "RPUSH", "l", b"a", b"b", b"c") == 3
    assert run(store, "LPUSH", "l", b"z") == 4
    assert run(store, "LRANGE", "l", "0", "-1") == [b"z", b"a", b"b", b"c"]
    assert run(store, "LLEN", "l") == 4
    assert run(store, "LPOP", "l") == b"z"
    assert run(store, "RPOP", "l") == b"c"
    assert run(store, "LRANGE", "l", "0", "-1") == [b"a", b"b"]


def test_type():
    store = Store()
    run(store, "SET", "s", "v")
    run(store, "RPUSH", "l", "a")
    assert run(store, "TYPE", "s") == SimpleString("string")
    assert run(store, "TYPE", "l") == SimpleString("list")
    assert run(store, "TYPE", "missing") == SimpleString("none")


def test_keys_glob():
    store = Store()
    run(store, "SET", "user:1", "a")
    run(store, "SET", "user:2", "b")
    run(store, "SET", "other", "c")
    assert sorted(run(store, "KEYS", "user:*")) == [b"user:1", b"user:2"]
    assert len(run(store, "KEYS", "*")) == 3


def test_flushall():
    store = Store()
    run(store, "SET", "a", "1")
    run(store, "RPUSH", "l", "x")
    assert run(store, "FLUSHALL") == SimpleString("OK")
    assert run(store, "KEYS", "*") == []


def test_wrongtype():
    store = Store()
    run(store, "RPUSH", "l", "a")
    assert isinstance(run(store, "GET", "l"), Error)
    assert isinstance(run(store, "INCR", "l"), Error)


def test_unknown_command():
    store = Store()
    assert isinstance(run(store, "NOPE"), Error)
