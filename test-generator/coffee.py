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
    default; double quotes are chosen only when the text contains an apostrophe
    (and no double quote) so it need not be escaped -- matching how these specs
    are conventionally written.
    """
    text = str(value)
    body = "".join(_CONTROL_ESCAPES.get(char, char) for char in text)
    if "'" in text and '"' not in text:
        return f'"{body}"'
    return "'" + body.replace("'", "\\'") + "'"


def coffee_array(items):
    """Render an iterable of already-rendered CoffeeScript expressions as an array."""
    return "[" + ", ".join(items) + "]"


def coffee_string_array(values):
    """Render an iterable of Python values as an array of CoffeeScript strings."""
    return coffee_array(coffee_string(value) for value in values)
