"""Small helpers for rendering CoffeeScript literals.

Shared by the generic engine and the per-exercise renderers so that every
exercise quotes/escapes strings the same way.
"""


def coffee_string(value):
    """Render a Python value as a single-quoted CoffeeScript string literal."""
    text = str(value)
    escaped = text.replace("\\", "\\\\").replace("'", "\\'")
    return f"'{escaped}'"


def coffee_array(items):
    """Render an iterable of already-rendered CoffeeScript expressions as an array."""
    return "[" + ", ".join(items) + "]"


def coffee_string_array(values):
    """Render an iterable of Python values as an array of CoffeeScript strings."""
    return coffee_array(coffee_string(value) for value in values)
