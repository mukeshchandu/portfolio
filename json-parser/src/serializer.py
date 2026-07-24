"""Serialize Python values back to JSON text.

This is written from scratch so the command line tool can pretty print and
minify without leaning on the standard library json module.
"""

_ESCAPE_MAP = {
    '"': '\\"',
    "\\": "\\\\",
    "\b": "\\b",
    "\f": "\\f",
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
}


def _encode_string(value):
    out = ['"']
    for ch in value:
        if ch in _ESCAPE_MAP:
            out.append(_ESCAPE_MAP[ch])
        elif ord(ch) < 0x20:
            out.append("\\u{0:04x}".format(ord(ch)))
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _encode_number(value):
    if isinstance(value, bool):
        # bool is a subclass of int, handle it before the number branch.
        return "true" if value else "false"
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError("Cannot serialize non-finite float {0!r}".format(value))
        return repr(value)
    return str(value)


def dumps(value, indent=None):
    """Serialize a Python value to JSON text.

    When indent is None the output is minified (no insignificant whitespace).
    When indent is an integer the output is pretty printed with that many
    spaces per nesting level.
    """
    parts = []
    _write(value, parts, indent, 0)
    return "".join(parts)


def _write(value, parts, indent, depth):
    if value is None:
        parts.append("null")
    elif value is True:
        parts.append("true")
    elif value is False:
        parts.append("false")
    elif isinstance(value, str):
        parts.append(_encode_string(value))
    elif isinstance(value, (int, float)):
        parts.append(_encode_number(value))
    elif isinstance(value, dict):
        _write_object(value, parts, indent, depth)
    elif isinstance(value, (list, tuple)):
        _write_array(value, parts, indent, depth)
    else:
        raise TypeError("Cannot serialize value of type {0}".format(type(value).__name__))


def _write_object(obj, parts, indent, depth):
    if not obj:
        parts.append("{}")
        return
    parts.append("{")
    items = list(obj.items())
    for i, (key, val) in enumerate(items):
        if not isinstance(key, str):
            raise TypeError("Object keys must be strings")
        _newline_indent(parts, indent, depth + 1)
        parts.append(_encode_string(key))
        parts.append(": " if indent is not None else ":")
        _write(val, parts, indent, depth + 1)
        if i < len(items) - 1:
            parts.append(",")
    _newline_indent(parts, indent, depth)
    parts.append("}")


def _write_array(arr, parts, indent, depth):
    if not arr:
        parts.append("[]")
        return
    parts.append("[")
    for i, val in enumerate(arr):
        _newline_indent(parts, indent, depth + 1)
        _write(val, parts, indent, depth + 1)
        if i < len(arr) - 1:
            parts.append(",")
    _newline_indent(parts, indent, depth)
    parts.append("]")


def _newline_indent(parts, indent, depth):
    if indent is not None:
        parts.append("\n")
        parts.append(" " * (indent * depth))
