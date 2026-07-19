"""Test rendering specific to the `bob` exercise.

Bob's solution is a `Bob` class, so the generated spec constructs one shared
instance and calls `bob.hey` in each test.
"""

from coffee import coffee_string

# Local binding produced by `<FUNCTION_NAME> = require './<slug>'`. Bob exports
# a class, so this is the class name rather than the case `property`.
FUNCTION_NAME = "Bob"

# Shared setup emitted inside the `describe` block, before the tests.
SETUP_LINES = ["bob = new Bob()"]


def render_body(case):
    """Return the CoffeeScript lines forming one test's body."""
    message = coffee_string(case["input"]["heyBob"])
    answer = coffee_string(case["expected"])
    return [
        f"result = bob.hey {message}",
        f"expect(result).toEqual {answer}",
    ]
