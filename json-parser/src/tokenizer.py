"""Hand written tokenizer (lexer) for JSON.

The tokenizer walks the raw text one character at a time and emits a flat list
of tokens for the parser to consume. It tracks the line and column of every
token so that errors can be reported at a precise location.

The grammar of the lexical tokens follows RFC 8259:

    string  = quotation-mark *char quotation-mark
    number  = [ minus ] int [ frac ] [ exp ]
    literal = "true" / "false" / "null"
    struct  = "{" / "}" / "[" / "]" / ":" / ","
"""

from .errors import JSONParseError


class TokenType(object):
    LBRACE = "LBRACE"
    RBRACE = "RBRACE"
    LBRACKET = "LBRACKET"
    RBRACKET = "RBRACKET"
    COLON = "COLON"
    COMMA = "COMMA"
    STRING = "STRING"
    NUMBER = "NUMBER"
    TRUE = "TRUE"
    FALSE = "FALSE"
    NULL = "NULL"
    EOF = "EOF"


class Token(object):
    __slots__ = ("type", "value", "line", "column")

    def __init__(self, type_, value, line, column):
        self.type = type_
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return "Token({0}, {1!r}, line={2}, col={3})".format(
            self.type, self.value, self.line, self.column
        )

    def __eq__(self, other):
        if not isinstance(other, Token):
            return NotImplemented
        return (
            self.type == other.type
            and self.value == other.value
            and self.line == other.line
            and self.column == other.column
        )


_STRUCTURAL = {
    "{": TokenType.LBRACE,
    "}": TokenType.RBRACE,
    "[": TokenType.LBRACKET,
    "]": TokenType.RBRACKET,
    ":": TokenType.COLON,
    ",": TokenType.COMMA,
}

_WHITESPACE = " \t\n\r"

_SIMPLE_ESCAPES = {
    '"': '"',
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}


class _Scanner(object):
    """Cursor over the source text that knows its line and column."""

    def __init__(self, text):
        self.text = text
        self.length = len(text)
        self.pos = 0
        self.line = 1
        self.column = 1

    def peek(self):
        if self.pos >= self.length:
            return None
        return self.text[self.pos]

    def advance(self):
        ch = self.text[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    def error(self, message):
        return JSONParseError(message, self.line, self.column)


def tokenize(text):
    """Convert JSON source text into a list of tokens ending with EOF."""
    scanner = _Scanner(text)
    tokens = []

    while True:
        ch = scanner.peek()
        if ch is None:
            tokens.append(Token(TokenType.EOF, None, scanner.line, scanner.column))
            return tokens

        if ch in _WHITESPACE:
            scanner.advance()
            continue

        if ch in _STRUCTURAL:
            line, column = scanner.line, scanner.column
            scanner.advance()
            tokens.append(Token(_STRUCTURAL[ch], ch, line, column))
            continue

        if ch == '"':
            tokens.append(_read_string(scanner))
            continue

        if ch == "-" or ch.isdigit():
            tokens.append(_read_number(scanner))
            continue

        if ch.isalpha():
            tokens.append(_read_literal(scanner))
            continue

        raise scanner.error("Unexpected character {0!r}".format(ch))


def _read_string(scanner):
    line, column = scanner.line, scanner.column
    scanner.advance()  # opening quote
    chars = []

    while True:
        ch = scanner.peek()
        if ch is None:
            raise scanner.error("Unterminated string")

        if ch == '"':
            scanner.advance()
            return Token(TokenType.STRING, "".join(chars), line, column)

        if ch == "\\":
            scanner.advance()
            chars.append(_read_escape(scanner))
            continue

        # Raw control characters are not allowed inside JSON strings.
        if ord(ch) < 0x20:
            raise scanner.error(
                "Control character U+{0:04X} must be escaped".format(ord(ch))
            )

        chars.append(scanner.advance())


def _read_escape(scanner):
    esc = scanner.peek()
    if esc is None:
        raise scanner.error("Unterminated escape sequence")

    if esc in _SIMPLE_ESCAPES:
        scanner.advance()
        return _SIMPLE_ESCAPES[esc]

    if esc == "u":
        scanner.advance()
        code = _read_hex4(scanner)
        # High surrogate: must be followed by a low surrogate to form one code point.
        if 0xD800 <= code <= 0xDBFF:
            if scanner.peek() == "\\":
                scanner.advance()
                if scanner.peek() == "u":
                    scanner.advance()
                    low = _read_hex4(scanner)
                    if 0xDC00 <= low <= 0xDFFF:
                        combined = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                        return chr(combined)
                    raise scanner.error(
                        "Invalid low surrogate \\u{0:04X}".format(low)
                    )
                raise scanner.error("Expected \\u after high surrogate")
            raise scanner.error("Unpaired high surrogate \\u{0:04X}".format(code))
        if 0xDC00 <= code <= 0xDFFF:
            raise scanner.error("Unexpected low surrogate \\u{0:04X}".format(code))
        return chr(code)

    raise scanner.error("Invalid escape sequence \\{0}".format(esc))


def _read_hex4(scanner):
    digits = []
    for _ in range(4):
        ch = scanner.peek()
        if ch is None or ch not in "0123456789abcdefABCDEF":
            raise scanner.error("Invalid \\u escape: expected 4 hex digits")
        digits.append(scanner.advance())
    return int("".join(digits), 16)


def _read_number(scanner):
    line, column = scanner.line, scanner.column
    start = scanner.pos

    if scanner.peek() == "-":
        scanner.advance()

    # Integer part: a single zero, or a non-zero digit followed by more digits.
    if scanner.peek() == "0":
        scanner.advance()
    elif scanner.peek() is not None and scanner.peek().isdigit():
        while scanner.peek() is not None and scanner.peek().isdigit():
            scanner.advance()
    else:
        raise scanner.error("Invalid number: expected a digit")

    is_float = False

    # Fractional part.
    if scanner.peek() == ".":
        is_float = True
        scanner.advance()
        if scanner.peek() is None or not scanner.peek().isdigit():
            raise scanner.error("Invalid number: expected digit after decimal point")
        while scanner.peek() is not None and scanner.peek().isdigit():
            scanner.advance()

    # Exponent part.
    if scanner.peek() in ("e", "E"):
        is_float = True
        scanner.advance()
        if scanner.peek() in ("+", "-"):
            scanner.advance()
        if scanner.peek() is None or not scanner.peek().isdigit():
            raise scanner.error("Invalid number: expected digit in exponent")
        while scanner.peek() is not None and scanner.peek().isdigit():
            scanner.advance()

    raw = scanner.text[start:scanner.pos]
    value = float(raw) if is_float else int(raw)
    return Token(TokenType.NUMBER, value, line, column)


_LITERALS = {
    "true": (TokenType.TRUE, True),
    "false": (TokenType.FALSE, False),
    "null": (TokenType.NULL, None),
}


def _read_literal(scanner):
    line, column = scanner.line, scanner.column
    start = scanner.pos
    while scanner.peek() is not None and scanner.peek().isalpha():
        scanner.advance()
    word = scanner.text[start:scanner.pos]
    if word in _LITERALS:
        type_, value = _LITERALS[word]
        return Token(type_, value, line, column)
    raise JSONParseError("Unknown literal {0!r}".format(word), line, column)
