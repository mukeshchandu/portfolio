"""Command line interface for the JSON parser.

Usage:
    python -m src.cli [options] [FILE]

Reads JSON from FILE or from standard input, validates it with the hand
written parser, and prints it back pretty printed or minified.
"""

import argparse
import sys

from .errors import JSONParseError
from .parser import loads
from .serializer import dumps


def build_arg_parser():
    parser = argparse.ArgumentParser(
        prog="json-parser",
        description="Validate, pretty print, or minify JSON from a file or stdin.",
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="Path to a JSON file. Reads standard input when omitted.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty print the document (this is the default).",
    )
    mode.add_argument(
        "--minify",
        action="store_true",
        help="Minify the document onto a single line.",
    )
    mode.add_argument(
        "--validate",
        action="store_true",
        help="Only validate; print OK and exit without emitting the document.",
    )
    parser.add_argument(
        "--indent",
        type=int,
        default=2,
        help="Number of spaces per level when pretty printing (default 2).",
    )
    parser.add_argument(
        "--reject-duplicate-keys",
        action="store_true",
        help="Treat repeated object keys as an error.",
    )
    return parser


def run(argv=None):
    args = build_arg_parser().parse_args(argv)

    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as handle:
                text = handle.read()
        except OSError as exc:
            sys.stderr.write("error: cannot read {0}: {1}\n".format(args.file, exc))
            return 2
    else:
        text = sys.stdin.read()

    duplicate_keys = "reject" if args.reject_duplicate_keys else "last"

    try:
        value = loads(text, duplicate_keys=duplicate_keys)
    except JSONParseError as exc:
        sys.stderr.write("error: {0}\n".format(exc))
        return 1

    if args.validate:
        sys.stdout.write("OK\n")
        return 0

    if args.minify:
        sys.stdout.write(dumps(value) + "\n")
    else:
        sys.stdout.write(dumps(value, indent=args.indent) + "\n")
    return 0


def main():
    sys.exit(run())


if __name__ == "__main__":
    main()
