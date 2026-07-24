import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from mini_redis.protocol import (
    Error,
    Parser,
    SimpleString,
    encode,
    encode_command,
)


def roundtrip(value):
    parser = Parser()
    parser.feed(encode(value))
    decoded, ok = parser.parse()
    assert ok
    return decoded


def test_simple_string_roundtrip():
    assert roundtrip(SimpleString("OK")) == SimpleString("OK")


def test_error_roundtrip():
    assert roundtrip(Error("ERR bad")) == Error("ERR bad")


def test_integer_roundtrip():
    assert roundtrip(12345) == 12345
    assert roundtrip(-7) == -7


def test_bulk_string_roundtrip():
    assert roundtrip("hello") == b"hello"
    assert roundtrip(b"binary\x00data") == b"binary\x00data"


def test_null_roundtrip():
    assert roundtrip(None) is None


def test_array_roundtrip():
    assert roundtrip(["SET", "k", "v"]) == [b"SET", b"k", b"v"]


def test_nested_array_roundtrip():
    value = [1, "two", [3, "four"]]
    assert roundtrip(value) == [1, b"two", [3, b"four"]]


def test_empty_array():
    assert roundtrip([]) == []


def test_encode_command():
    assert encode_command("SET", "k", 1) == b"*3\r\n$3\r\nSET\r\n$1\r\nk\r\n$1\r\n1\r\n"


def test_partial_then_complete():
    parser = Parser()
    full = encode(["PING"])
    parser.feed(full[:3])
    value, ok = parser.parse()
    assert not ok
    parser.feed(full[3:])
    value, ok = parser.parse()
    assert ok and value == [b"PING"]


def test_multiple_messages_in_buffer():
    parser = Parser()
    parser.feed(encode(["PING"]) + encode(["ECHO", "hi"]))
    first, ok = parser.parse()
    assert ok and first == [b"PING"]
    second, ok = parser.parse()
    assert ok and second == [b"ECHO", b"hi"]
