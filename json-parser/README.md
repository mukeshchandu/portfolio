# json-parser

A JSON parser written from scratch in Python, with a hand written tokenizer and
a recursive descent parser. It does not use the standard library `json` module
anywhere inside the parser. The `json` module shows up only in the test suite,
where it acts as a trusted oracle, and in the benchmark, where it is the
baseline to measure against.

## Overview

I wanted to understand how a real parser turns a stream of characters into
structured data, so I built one end to end. The pipeline has three stages:

1. A tokenizer that scans the raw text one character at a time and emits tokens
   for braces, brackets, colons, commas, strings, numbers, and the literals
   `true`, `false`, and `null`. It tracks the line and column of every token.
2. A recursive descent parser that walks the token stream and builds native
   Python values (`dict`, `list`, `str`, `int`, `float`, `bool`, `None`).
3. A serializer that turns those values back into JSON text for the command
   line tool, so pretty printing and minifying also avoid the standard library.

The result parses the same values as `json.loads` across a large battery of
documents and rejects invalid input with clear line and column information.

## Features

- Full string escape handling: `\"`, `\\`, `\/`, `\b`, `\f`, `\n`, `\r`, `\t`,
  and `\uXXXX` unicode escapes, including surrogate pairs for characters outside
  the basic multilingual plane (for example emoji).
- Complete number support: integers, decimals, negative values, and exponents
  in both `e` and `E` forms with optional sign. Integers stay `int`, anything
  with a fraction or exponent becomes `float`, matching the standard library.
- Precise error reporting with 1-based line and column for every failure.
- Strict validation that rejects trailing commas, unquoted keys, missing colons,
  leading zeros, lone surrogates, raw control characters in strings, and
  trailing content after the top level value.
- Configurable duplicate key handling: keep the last value (the default, which
  matches the standard library) or reject duplicates outright.
- A command line tool with `--pretty`, `--minify`, and `--validate` modes that
  reads from a file or standard input.

## Tech stack

- Python 3.9, standard library only.
- `unittest` for the test suite.
- `matplotlib` is optional and only used to render the benchmark chart.

## How to run

Run the command line tool against a file or piped input.

Pretty print (the default):

```bash
echo '{"name":"café ❤","nums":[1,2.5,-3e2],"ok":true}' | python3 -m src.cli
```

Minify a document:

```bash
echo '{ "a" : 1 , "b" : [ 2 , 3 ] }' | python3 -m src.cli --minify
```

Validate only, printing `OK` on success:

```bash
python3 -m src.cli --validate data.json
```

Choose the indent width or reject duplicate keys:

```bash
python3 -m src.cli --indent 4 data.json
python3 -m src.cli --reject-duplicate-keys data.json
```

Use it as a library:

```python
from src.parser import loads
value = loads('{"items": [1, 2, 3], "ok": true}')
```

Run the tests and the benchmark:

```bash
python3 -m unittest discover -s tests
python3 benchmark.py
```

## Grammar

The parser implements the grammar from RFC 8259:

```
json    = value
value   = object | array | string | number | "true" | "false" | "null"
object  = "{" [ member *( "," member ) ] "}"
member  = string ":" value
array   = "[" [ value *( "," value ) ] "]"
string  = quotation-mark *char quotation-mark
number  = [ "-" ] int [ frac ] [ exp ]
int     = "0" | ( digit1-9 *digit )
frac    = "." 1*digit
exp     = ( "e" | "E" ) [ "+" | "-" ] 1*digit
```

Insignificant whitespace (space, tab, newline, carriage return) is allowed
between tokens and is skipped by the tokenizer.

## Error handling

Every failure raises a `JSONParseError` (a subclass of `ValueError`) that
carries the offending `line` and `column`, both 1-based. The message reads
naturally and points at the exact spot:

```
error: Trailing comma is not allowed in object at line 1, column 8
error: Expected ':' after object key 'a' at line 2, column 7
error: Unpaired high surrogate \uD83D at line 1, column 12
error: Invalid number: expected digit after decimal point at line 1, column 3
```

The command line tool prints these to standard error and exits with status 1
for a parse error, or status 2 when the input file cannot be read.

## Results

Numbers below are produced by `benchmark.py` and saved to
[results/results.md](results/results.md), along with a parse time chart at
[results/parse_time_vs_size.png](results/parse_time_vs_size.png).

Correctness:

- 49 of 49 valid documents match the `json.loads` oracle exactly.
- 41 of 41 invalid documents are rejected with a parse error.
- 90 correctness cases in total.

Throughput on lists of realistic records, measured on Python 3.9.6:

| Records | Size (KB) | From-scratch (MB/s) | stdlib (MB/s) | Slowdown |
| ------: | --------: | ------------------: | ------------: | -------: |
| 100 | 16.0 | 2.33 | 213.66 | 91.8x |
| 1000 | 167.1 | 2.26 | 181.83 | 80.5x |
| 5000 | 865.1 | 2.22 | 169.90 | 76.6x |

The standard library parser is written in C, so it is far faster. A pure Python
parser landing around 2.3 MB/s with a roughly 80x gap is the expected and honest
outcome. The value here is the design, the strictness, and the error reporting,
not raw speed.

## Project structure

```
json-parser/
├── src/
│   ├── __init__.py       package exports
│   ├── errors.py         JSONParseError with line and column
│   ├── tokenizer.py      hand written lexer
│   ├── parser.py         recursive descent parser
│   ├── serializer.py     JSON writer for the CLI
│   └── cli.py            command line tool
├── tests/
│   ├── cases.py          valid and invalid document batteries
│   ├── test_parser.py    correctness against the stdlib oracle
│   └── test_cli.py       command line behavior
├── benchmark.py          throughput comparison and chart
├── results/              benchmark artifacts
├── README.md
├── requirements.txt
├── LICENSE
└── .gitignore
```

## Extensions

Ideas I would explore next:

- A streaming parser that yields events for very large documents instead of
  building the whole tree in memory.
- Optional support for relaxed inputs such as comments and trailing commas
  behind a strict or lenient flag.
- A location-aware value tree that remembers where each value came from, useful
  for tooling and editors.
- Preserving key order and offering a mode that keeps every value for duplicate
  keys rather than collapsing to one.
