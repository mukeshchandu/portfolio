"""Shared batteries of valid and invalid JSON documents.

VALID_CASES are parsed by both the hand written parser and the standard library
json module; the two results must be equal. INVALID_CASES must each raise a
JSONParseError.
"""

VALID_CASES = [
    # Literals and scalars at the top level.
    "true",
    "false",
    "null",
    "0",
    "-0",
    "42",
    "-42",
    "3.14",
    "-3.14",
    "1e10",
    "1E10",
    "1e+10",
    "1e-10",
    "-2.5e-3",
    "0.5",
    "123456789012345678901234567890",
    '"hello"',
    '""',
    '"with spaces"',
    '"tab\\tseparated"',
    '"newline\\nhere"',
    '"quote \\" backslash \\\\ slash \\/"',
    '"unicode \\u00e9 \\u2764"',
    '"surrogate \\ud83d\\ude00"',
    '"control \\u0000 \\u001f"',
    '"\\b\\f\\n\\r\\t"',

    # Empty containers.
    "{}",
    "[]",
    "[ ]",
    "{ }",

    # Flat arrays.
    "[1, 2, 3]",
    "[true, false, null]",
    '["a", "b", "c"]',
    "[1, 2.0, -3, 4e2]",
    "[[1], [2], [3]]",

    # Flat objects.
    '{"a": 1}',
    '{"a": 1, "b": 2, "c": 3}',
    '{"nested": {"deep": {"value": 1}}}',
    '{"list": [1, 2, {"x": [true, null]}]}',

    # Whitespace handling.
    "  \n\t [ 1 , 2 , 3 ] \n ",
    '{\n  "a": 1,\n  "b": [2, 3]\n}',

    # Duplicate keys (last wins, matching stdlib).
    '{"a": 1, "a": 2}',

    # Unicode keys and values.
    '{"\\u00e9": "caf\\u00e9"}',
    '{"emoji": "\\ud83c\\udf89"}',

    # A larger realistic document.
    (
        '{'
        '"id": 12345, '
        '"name": "Sample Record", '
        '"active": true, '
        '"score": 98.6, '
        '"tags": ["alpha", "beta", "gamma"], '
        '"metadata": {"created": "2026-01-01", "revisions": [1, 2, 3], "owner": null}, '
        '"coordinates": [-73.985, 40.748], '
        '"nested": {"a": {"b": {"c": {"d": [1, 2, 3, {"e": false}]}}}}'
        '}'
    ),
]


def deep_structure(depth):
    """Build a deeply nested valid document as a string."""
    return "[" * depth + "1" + "]" * depth


# A handful of programmatically built deep documents.
VALID_CASES.extend(deep_structure(d) for d in (5, 20, 50, 100))


INVALID_CASES = [
    ("", "empty input"),
    ("   ", "whitespace only"),
    ("{", "unterminated object"),
    ("[", "unterminated array"),
    ("}", "stray closing brace"),
    ("]", "stray closing bracket"),
    ("[1, 2,]", "trailing comma in array"),
    ('{"a": 1,}', "trailing comma in object"),
    ("[1 2]", "missing comma in array"),
    ('{"a" 1}', "missing colon in object"),
    ('{"a": 1 "b": 2}', "missing comma in object"),
    ("{a: 1}", "unquoted key"),
    ("{'a': 1}", "single quoted key"),
    ("[1, 2] [3, 4]", "trailing content"),
    ("truee", "bad literal"),
    ("nul", "incomplete literal"),
    ("True", "wrong case literal"),
    ("01", "leading zero number"),
    ("-", "lone minus"),
    ("1.", "trailing decimal point"),
    (".5", "leading decimal point"),
    ("1e", "empty exponent"),
    ("1e+", "empty signed exponent"),
    ("+1", "leading plus"),
    ('"unterminated', "unterminated string"),
    ('"bad escape \\x"', "invalid escape"),
    ('"bad unicode \\u12"', "short unicode escape"),
    ('"bad unicode \\uZZZZ"', "non hex unicode escape"),
    ('"lone high \\ud83d"', "unpaired high surrogate"),
    ('"lone low \\ude00"', "unexpected low surrogate"),
    ('"raw\ttab"', "raw control character in string"),
    ('{"a": }', "missing value in object"),
    ("[, 1]", "leading comma in array"),
    (",", "lone comma"),
    (":", "lone colon"),
    ('{"a": 1, }', "trailing comma with space"),
    ("[1,, 2]", "double comma"),
    ("NaN", "not a number literal"),
    ("Infinity", "infinity literal"),
    ('{"a": 1', "unterminated object after member"),
    ('["a"', "unterminated array after value"),
]
