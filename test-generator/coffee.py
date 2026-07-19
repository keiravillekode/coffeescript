"""Small helpers for rendering CoffeeScript literals.

Shared by the generic engine and the per-exercise renderers so that every
exercise quotes/escapes strings the same way.
"""


# Control characters that must be written as escape sequences rather than
# embedded literally in a source string.
_CONTROL_ESCAPES = {"\\": "\\\\", "\n": "\\n", "\r": "\\r", "\t": "\\t"}


def coffee_string(value):
    """Render a Python value as a CoffeeScript string literal.

    Backslashes and control characters are escaped. Single quotes are used by
    default -- the track's prevailing style -- but double quotes are chosen when
    the text contains an apostrophe (so it need not be escaped) or a control-char
    escape (``\\n``/``\\r``/``\\t``), which specs conventionally double-quote when
    it sits inside content. In either case double quotes are only used when the
    text has no literal double quote of its own.
    """
    text = str(value)
    body = "".join(_CONTROL_ESCAPES.get(char, char) for char in text)
    prefers_double = "'" in text or any(char in text for char in "\n\r\t")
    if prefers_double and '"' not in text:
        return f'"{body}"'
    return "'" + body.replace("'", "\\'") + "'"


def coffee_array(items):
    """Render an iterable of already-rendered CoffeeScript expressions as an array."""
    return "[" + ", ".join(items) + "]"


def coffee_string_array(values):
    """Render an iterable of Python values as an array of CoffeeScript strings."""
    return coffee_array(coffee_string(value) for value in values)
