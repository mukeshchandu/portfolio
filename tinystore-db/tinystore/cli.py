"""Command line interface for TinyStore.

Usage examples::

    python -m tinystore.cli --db ./mydb put name alice
    python -m tinystore.cli --db ./mydb get name
    python -m tinystore.cli --db ./mydb delete name
    python -m tinystore.cli --db ./mydb scan
    python -m tinystore.cli --db ./mydb compact
    python -m tinystore.cli --db ./mydb stats
"""

import argparse
import json
import sys

from .store import TinyStore


def build_parser():
    parser = argparse.ArgumentParser(
        prog="tinystore",
        description="Persistent key-value store with WAL and LSM-style storage.",
    )
    parser.add_argument("--db", default="./tinystore-data", help="database directory")
    sub = parser.add_subparsers(dest="command", required=True)

    p_put = sub.add_parser("put", help="store a key/value pair")
    p_put.add_argument("key")
    p_put.add_argument("value")

    p_get = sub.add_parser("get", help="read a value by key")
    p_get.add_argument("key")

    p_del = sub.add_parser("delete", help="delete a key")
    p_del.add_argument("key")

    sub.add_parser("scan", help="list all live key/value pairs")
    sub.add_parser("compact", help="merge segments and drop dead keys")
    sub.add_parser("stats", help="show storage statistics")

    return parser


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    args = build_parser().parse_args(argv)

    store = TinyStore(args.db)
    try:
        if args.command == "put":
            store.put(args.key, args.value)
            print("OK")
        elif args.command == "get":
            value = store.get(args.key)
            if value is None:
                print("(nil)")
                return 1
            print(value)
        elif args.command == "delete":
            store.delete(args.key)
            print("OK")
        elif args.command == "scan":
            for key, value in store.scan():
                print("%s\t%s" % (key, value))
        elif args.command == "compact":
            live = store.compact()
            print("compacted, %d live keys" % live)
        elif args.command == "stats":
            print(json.dumps(store.stats(), indent=2))
    finally:
        store.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
