"""Correctness tests for the hand written JSON parser.

Valid documents are checked against the standard library json module, which
acts purely as a trusted oracle here (it is never used inside the parser).
"""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.parser import loads, JSONParseError  # noqa: E402
from src.serializer import dumps  # noqa: E402
from tests.cases import VALID_CASES, INVALID_CASES  # noqa: E402


class TestValidAgainstOracle(unittest.TestCase):
    def test_matches_stdlib(self):
        for text in VALID_CASES:
            with self.subTest(document=text[:60]):
                self.assertEqual(loads(text), json.loads(text))

    def test_types_preserved(self):
        self.assertIsInstance(loads("42"), int)
        self.assertIsInstance(loads("42.0"), float)
        self.assertIsInstance(loads("true"), bool)
        self.assertIsInstance(loads('"x"'), str)
        self.assertIsInstance(loads("[]"), list)
        self.assertIsInstance(loads("{}"), dict)
        self.assertIsNone(loads("null"))

    def test_bool_not_int(self):
        # true must be the bool True, not the integer 1.
        value = loads("[true, 1]")
        self.assertIs(value[0], True)
        self.assertIsInstance(value[1], int)
        self.assertNotIsInstance(value[1], bool)


class TestInvalidRaises(unittest.TestCase):
    def test_all_invalid_raise(self):
        for text, description in INVALID_CASES:
            with self.subTest(case=description):
                with self.assertRaises(JSONParseError):
                    loads(text)

    def test_error_has_line_and_column(self):
        with self.assertRaises(JSONParseError) as ctx:
            loads('{\n  "a": 1,\n}')
        self.assertEqual(ctx.exception.line, 3)
        self.assertIsInstance(ctx.exception.column, int)

    def test_error_column_on_first_line(self):
        with self.assertRaises(JSONParseError) as ctx:
            loads("[1, 2,]")
        self.assertEqual(ctx.exception.line, 1)

    def test_loads_rejects_non_string(self):
        with self.assertRaises(TypeError):
            loads(b"true")


class TestUnicodeAndEscapes(unittest.TestCase):
    def test_surrogate_pair(self):
        self.assertEqual(loads('"\\ud83d\\ude00"'), "\U0001f600")

    def test_all_simple_escapes(self):
        self.assertEqual(loads('"\\"\\\\\\/\\b\\f\\n\\r\\t"'), '"\\/\b\f\n\r\t')

    def test_basic_multilingual_plane(self):
        self.assertEqual(loads('"\\u00e9"'), "é")


class TestDuplicateKeys(unittest.TestCase):
    def test_last_wins_by_default(self):
        self.assertEqual(loads('{"a": 1, "a": 2}'), {"a": 2})

    def test_reject_mode(self):
        with self.assertRaises(JSONParseError):
            loads('{"a": 1, "a": 2}', duplicate_keys="reject")


class TestRoundTrip(unittest.TestCase):
    def test_dumps_then_loads_is_identity(self):
        for text in VALID_CASES:
            with self.subTest(document=text[:60]):
                value = loads(text)
                self.assertEqual(loads(dumps(value)), value)

    def test_minify_matches_stdlib_semantics(self):
        for text in VALID_CASES:
            with self.subTest(document=text[:60]):
                value = loads(text)
                self.assertEqual(json.loads(dumps(value)), json.loads(text))

    def test_pretty_is_reparseable(self):
        value = loads('{"a": [1, 2, {"b": true}], "c": null}')
        pretty = dumps(value, indent=2)
        self.assertIn("\n", pretty)
        self.assertEqual(loads(pretty), value)


if __name__ == "__main__":
    unittest.main(verbosity=2)
