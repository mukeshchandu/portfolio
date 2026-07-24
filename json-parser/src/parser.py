"""Recursive descent parser for JSON.

The parser consumes the token stream produced by the tokenizer and builds native
Python values. It implements the RFC 8259 grammar:

    json    = value
    value   = object / array / string / number / "true" / "false" / "null"
    object  = "{" [ member *( "," member ) ] "}"
    member  = string ":" value
    array   = "[" [ value *( "," value ) ] "]"

Invalid input raises JSONParseError with a precise line and column.
"""

from .errors import JSONParseError
from .tokenizer import tokenize, TokenType


class _Parser(object):
    def __init__(self, tokens, duplicate_keys="last"):
        self.tokens = tokens
        self.index = 0
        self.duplicate_keys = duplicate_keys

    @property
    def current(self):
        return self.tokens[self.index]

    def advance(self):
        token = self.tokens[self.index]
        self.index += 1
        return token

    def error(self, message, token=None):
        token = token or self.current
        return JSONParseError(message, token.line, token.column)

    def parse(self):
        value = self.parse_value()
        if self.current.type != TokenType.EOF:
            raise self.error(
                "Unexpected trailing content {0!r}".format(self.current.value)
            )
        return value

    def parse_value(self):
        token = self.current
        ttype = token.type

        if ttype == TokenType.LBRACE:
            return self.parse_object()
        if ttype == TokenType.LBRACKET:
            return self.parse_array()
        if ttype in (
            TokenType.STRING,
            TokenType.NUMBER,
            TokenType.TRUE,
            TokenType.FALSE,
            TokenType.NULL,
        ):
            self.advance()
            return token.value
        if ttype == TokenType.EOF:
            raise self.error("Unexpected end of input, expected a value")
        raise self.error("Unexpected token {0!r}".format(token.value))

    def parse_object(self):
        self.advance()  # consume "{"
        obj = {}

        if self.current.type == TokenType.RBRACE:
            self.advance()
            return obj

        while True:
            key_token = self.current
            if key_token.type != TokenType.STRING:
                raise self.error(
                    "Expected a string key in object, got {0!r}".format(
                        key_token.value
                    )
                )
            self.advance()
            key = key_token.value

            if self.current.type != TokenType.COLON:
                raise self.error(
                    "Expected ':' after object key {0!r}".format(key)
                )
            self.advance()

            value = self.parse_value()

            if key in obj and self.duplicate_keys == "reject":
                raise self.error(
                    "Duplicate object key {0!r}".format(key), key_token
                )
            obj[key] = value  # "last" wins, matching the stdlib default

            sep = self.current
            if sep.type == TokenType.COMMA:
                self.advance()
                if self.current.type == TokenType.RBRACE:
                    raise self.error("Trailing comma is not allowed in object")
                continue
            if sep.type == TokenType.RBRACE:
                self.advance()
                return obj
            raise self.error(
                "Expected ',' or '}}' in object, got {0!r}".format(sep.value)
            )

    def parse_array(self):
        self.advance()  # consume "["
        arr = []

        if self.current.type == TokenType.RBRACKET:
            self.advance()
            return arr

        while True:
            arr.append(self.parse_value())

            sep = self.current
            if sep.type == TokenType.COMMA:
                self.advance()
                if self.current.type == TokenType.RBRACKET:
                    raise self.error("Trailing comma is not allowed in array")
                continue
            if sep.type == TokenType.RBRACKET:
                self.advance()
                return arr
            raise self.error(
                "Expected ',' or ']' in array, got {0!r}".format(sep.value)
            )


def loads(text, duplicate_keys="last"):
    """Parse a JSON document from a string and return a Python value.

    duplicate_keys controls how repeated object keys are handled:
        "last"   keep the last value (the default, matching the stdlib)
        "reject" raise JSONParseError on the first repeat
    """
    if not isinstance(text, str):
        raise TypeError("loads() expects a str, got {0}".format(type(text).__name__))
    if duplicate_keys not in ("last", "reject"):
        raise ValueError("duplicate_keys must be 'last' or 'reject'")

    tokens = tokenize(text)
    if tokens[0].type == TokenType.EOF:
        raise JSONParseError("Empty input", 1, 1)
    return _Parser(tokens, duplicate_keys=duplicate_keys).parse()
