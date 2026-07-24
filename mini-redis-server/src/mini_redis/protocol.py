"""RESP2 protocol parser and serializer.

RESP (REdis Serialization Protocol) is the wire format Redis uses. This module
implements the RESP2 subset needed by the server: simple strings, errors,
integers, bulk strings, arrays and the null bulk string / null array.

The parser is incremental. Feed it bytes as they arrive from a socket and call
``parse`` repeatedly to pull complete messages out of the buffer. When a full
message is not yet available it returns ``(None, False)`` and keeps the partial
bytes for the next call.
"""

CRLF = b"\r\n"


class ProtocolError(Exception):
    """Raised when the incoming byte stream violates the RESP grammar."""


def encode(value):
    """Serialize a Python value into RESP bytes.

    Mapping used by the server replies:

    * ``SimpleString`` -> RESP simple string (+)
    * ``Error``        -> RESP error (-)
    * ``int``          -> RESP integer (:)
    * ``str``/``bytes``-> RESP bulk string ($)
    * ``None``         -> RESP null bulk string ($-1)
    * ``list``/``tuple`` -> RESP array (*)
    """
    if isinstance(value, SimpleString):
        return b"+" + value.data.encode() + CRLF
    if isinstance(value, Error):
        return b"-" + value.message.encode() + CRLF
    if isinstance(value, bool):
        # bool is a subclass of int, so guard it before the int branch.
        return b":" + (b"1" if value else b"0") + CRLF
    if isinstance(value, int):
        return b":" + str(value).encode() + CRLF
    if value is None:
        return b"$-1" + CRLF
    if isinstance(value, str):
        value = value.encode()
    if isinstance(value, bytes):
        return b"$" + str(len(value)).encode() + CRLF + value + CRLF
    if isinstance(value, (list, tuple)):
        parts = [b"*" + str(len(value)).encode() + CRLF]
        for item in value:
            parts.append(encode(item))
        return b"".join(parts)
    raise ProtocolError("cannot encode value of type %r" % type(value).__name__)


def encode_command(*args):
    """Encode a client command as a RESP array of bulk strings."""
    return encode([str(a) if not isinstance(a, (bytes, str)) else a for a in args])


class SimpleString:
    """Wrapper so a plain str can be sent as a RESP simple string (+OK)."""

    __slots__ = ("data",)

    def __init__(self, data):
        self.data = data

    def __eq__(self, other):
        return isinstance(other, SimpleString) and other.data == self.data

    def __repr__(self):
        return "SimpleString(%r)" % self.data


class Error:
    """Wrapper so a message can be sent as a RESP error (-ERR ...)."""

    __slots__ = ("message",)

    def __init__(self, message):
        self.message = message

    def __eq__(self, other):
        return isinstance(other, Error) and other.message == self.message

    def __repr__(self):
        return "Error(%r)" % self.message


class Parser:
    """Incremental RESP parser fed with raw socket bytes."""

    def __init__(self):
        self._buf = bytearray()

    def feed(self, data):
        """Append received bytes to the internal buffer."""
        self._buf.extend(data)

    def parse(self):
        """Try to parse one complete message from the buffer.

        Returns ``(value, True)`` when a message was decoded and consumed, or
        ``(None, False)`` when more bytes are required.
        """
        value, consumed = self._parse_at(0)
        if consumed is None:
            return None, False
        del self._buf[:consumed]
        return value, True

    def _find_line(self, start):
        idx = self._buf.find(CRLF, start)
        if idx == -1:
            return None, None
        return self._buf[start:idx], idx + 2

    def _parse_at(self, start):
        if start >= len(self._buf):
            return None, None
        prefix = self._buf[start:start + 1]
        line, after = self._find_line(start + 1)
        if line is None:
            return None, None

        if prefix == b"+":
            return SimpleString(line.decode()), after
        if prefix == b"-":
            return Error(line.decode()), after
        if prefix == b":":
            return int(line), after
        if prefix == b"$":
            length = int(line)
            if length == -1:
                return None, after
            end = after + length
            if end + 2 > len(self._buf):
                return None, None
            data = bytes(self._buf[after:end])
            return data, end + 2
        if prefix == b"*":
            count = int(line)
            if count == -1:
                return None, after
            items = []
            cursor = after
            for _ in range(count):
                item, cursor = self._parse_at(cursor)
                if cursor is None:
                    return None, None
                items.append(item)
            return items, cursor
        raise ProtocolError("unknown RESP type byte %r" % prefix)
