"""Asyncio TCP server speaking the RESP protocol."""

import argparse
import asyncio

from . import commands
from .protocol import Parser, encode
from .store import Store


class RedisServer:
    def __init__(self, host="127.0.0.1", port=6380, sweep_interval=1.0):
        self.host = host
        self.port = port
        self.sweep_interval = sweep_interval
        self.store = Store()
        self._server = None
        self._sweeper = None

    async def handle_client(self, reader, writer):
        parser = Parser()
        try:
            while True:
                data = await reader.read(65536)
                if not data:
                    break
                parser.feed(data)
                out = bytearray()
                while True:
                    message, ok = parser.parse()
                    if not ok:
                        break
                    if not isinstance(message, list):
                        # Inline/simple messages are not part of RESP2 command
                        # framing; ignore anything that is not an array.
                        continue
                    reply = commands.execute(self.store, message)
                    out.extend(encode(reply))
                if out:
                    writer.write(bytes(out))
                    await writer.drain()
        except (ConnectionResetError, BrokenPipeError):
            pass
        finally:
            writer.close()

    async def _sweep_loop(self):
        while True:
            await asyncio.sleep(self.sweep_interval)
            self.store.sweep_expired()

    async def start(self):
        self._server = await asyncio.start_server(
            self.handle_client, self.host, self.port
        )
        if self.sweep_interval:
            self._sweeper = asyncio.ensure_future(self._sweep_loop())
        return self._server

    async def serve_forever(self):
        await self.start()
        sock = self._server.sockets[0].getsockname()
        print("mini-redis-server listening on %s:%s" % (sock[0], sock[1]))
        async with self._server:
            await self._server.serve_forever()

    async def stop(self):
        if self._sweeper:
            self._sweeper.cancel()
        if self._server:
            self._server.close()
            await self._server.wait_closed()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Mini Redis RESP server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=6380)
    args = parser.parse_args(argv)
    server = RedisServer(host=args.host, port=args.port)
    try:
        asyncio.run(server.serve_forever())
    except KeyboardInterrupt:
        print("\nshutting down")


if __name__ == "__main__":
    main()
