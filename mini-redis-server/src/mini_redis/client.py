"""A tiny blocking client that speaks RESP over a raw socket.

This exists so the project is self contained and does not depend on redis-cli or
redis-py being installed. It is deliberately simple: one request, one response.
"""

import socket

from .protocol import Error, Parser, SimpleString, encode_command


class ClientError(Exception):
    pass


class RedisClient:
    def __init__(self, host="127.0.0.1", port=6380, timeout=5.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self._sock = None
        self._parser = Parser()

    def connect(self):
        self._sock = socket.create_connection((self.host, self.port), self.timeout)
        self._sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        return self

    def close(self):
        if self._sock:
            self._sock.close()
            self._sock = None

    def __enter__(self):
        return self.connect()

    def __exit__(self, *exc):
        self.close()

    def execute(self, *args):
        """Send one command and return the decoded reply.

        Simple strings are returned as plain ``str``, bulk strings as ``str``
        (decoded), integers as ``int``, arrays as ``list`` and errors raise
        :class:`ClientError`.
        """
        if self._sock is None:
            self.connect()
        self._sock.sendall(encode_command(*args))
        reply = self._read_reply()
        return self._simplify(reply)

    # convenience wrappers -------------------------------------------------
    def ping(self):
        return self.execute("PING")

    def set(self, key, value, **kwargs):
        args = ["SET", key, value]
        if "ex" in kwargs:
            args += ["EX", kwargs["ex"]]
        if "px" in kwargs:
            args += ["PX", kwargs["px"]]
        if kwargs.get("nx"):
            args.append("NX")
        if kwargs.get("xx"):
            args.append("XX")
        return self.execute(*args)

    def get(self, key):
        return self.execute("GET", key)

    # internal -------------------------------------------------------------
    def _read_reply(self):
        while True:
            value, ok = self._parser.parse()
            if ok:
                return value
            chunk = self._sock.recv(65536)
            if not chunk:
                raise ClientError("connection closed by server")
            self._parser.feed(chunk)

    @staticmethod
    def _simplify(reply):
        if isinstance(reply, Error):
            raise ClientError(reply.message)
        if isinstance(reply, SimpleString):
            return reply.data
        if isinstance(reply, (bytes, bytearray)):
            return reply.decode()
        if isinstance(reply, list):
            return [RedisClient._simplify(item) for item in reply]
        return reply
