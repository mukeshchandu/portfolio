"""Tests for the command line interface."""

import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import cli  # noqa: E402


class _Capture(object):
    """Context manager that redirects stdin, stdout, and stderr."""

    def __init__(self, stdin_text=""):
        self.stdin_text = stdin_text

    def __enter__(self):
        self._stdin = sys.stdin
        self._stdout = sys.stdout
        self._stderr = sys.stderr
        sys.stdin = io.StringIO(self.stdin_text)
        sys.stdout = io.StringIO()
        sys.stderr = io.StringIO()
        return self

    def __exit__(self, *exc):
        self.out = sys.stdout.getvalue()
        self.err = sys.stderr.getvalue()
        sys.stdin = self._stdin
        sys.stdout = self._stdout
        sys.stderr = self._stderr


class TestCLI(unittest.TestCase):
    def test_pretty_from_stdin(self):
        with _Capture('{"a":1,"b":[2,3]}') as cap:
            code = cli.run([])
        self.assertEqual(code, 0)
        self.assertIn('"a": 1', cap.out)
        self.assertIn("\n", cap.out)

    def test_minify_from_stdin(self):
        with _Capture('{\n  "a": 1,\n  "b": 2\n}') as cap:
            code = cli.run(["--minify"])
        self.assertEqual(code, 0)
        self.assertEqual(cap.out.strip(), '{"a":1,"b":2}')

    def test_validate_ok(self):
        with _Capture("[1, 2, 3]") as cap:
            code = cli.run(["--validate"])
        self.assertEqual(code, 0)
        self.assertEqual(cap.out.strip(), "OK")

    def test_invalid_returns_error_code(self):
        with _Capture("[1, 2,]") as cap:
            code = cli.run([])
        self.assertEqual(code, 1)
        self.assertIn("error:", cap.err)
        self.assertIn("line", cap.err)

    def test_custom_indent(self):
        with _Capture('{"a":1}') as cap:
            cli.run(["--indent", "4"])
        self.assertIn('    "a": 1', cap.out)

    def test_reject_duplicate_keys_flag(self):
        with _Capture('{"a":1,"a":2}') as cap:
            code = cli.run(["--reject-duplicate-keys"])
        self.assertEqual(code, 1)
        self.assertIn("Duplicate", cap.err)

    def test_missing_file(self):
        with _Capture() as cap:
            code = cli.run(["/no/such/file/here.json"])
        self.assertEqual(code, 2)
        self.assertIn("cannot read", cap.err)


if __name__ == "__main__":
    unittest.main(verbosity=2)
