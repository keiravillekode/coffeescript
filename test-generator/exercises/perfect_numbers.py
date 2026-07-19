"""Test rendering specific to the `perfect-numbers` exercise.

`PerfectNumbers` exposes a static `classify`. The spec nests one `describe`
block per canonical group (perfect / abundant / deficient / invalid), so this
renderer opts into grouping.
"""

from coffee import coffee_string

# Local binding produced by `<FUNCTION_NAME> = require './<slug>'`.
FUNCTION_NAME = "PerfectNumbers"

# Emit a nested `describe` block per canonical group.
GROUPED = True


def render_body(case):
    """Return the CoffeeScript lines forming one test's body.

    Body lines carry their own indentation *relative to the body*; the engine
    prepends the base indent for the test's nesting depth.
    """
    call = f"PerfectNumbers.classify({case['input']['number']})"
    expected = case["expected"]

    if isinstance(expected, dict) and "error" in expected:
        message = coffee_string(expected["error"])
        return [
            "expect ->",
            f"  {call}",
            f".toThrow new Error({message})",
        ]

    return [f"expect({call}).toEqual {coffee_string(expected)}"]
