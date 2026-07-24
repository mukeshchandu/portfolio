"""Error type shared by the tokenizer and parser."""


class JSONParseError(ValueError):
    """Raised when the input text is not valid JSON.

    The message always carries the 1-based line and column of the offending
    character so a caller can point straight at the problem.
    """

    def __init__(self, message, line, column):
        self.raw_message = message
        self.line = line
        self.column = column
        super().__init__("{0} at line {1}, column {2}".format(message, line, column))
