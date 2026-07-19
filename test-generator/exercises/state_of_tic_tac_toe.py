"""Test rendering specific to the `state-of-tic-tac-toe` exercise.

The generic engine (``generate.py``) handles everything that is the same for
every exercise: reading ``canonical-data.json`` and ``tests.toml``, ordering
and filtering cases, the ``describe`` scaffolding, and choosing ``it``/``xit``.

Everything that depends on *this* exercise's shape lives here:
  * the name bound by the generated ``require`` line, and
  * how a single canonical case becomes the body of a test.
"""

from coffee import coffee_string, coffee_string_array

# Local binding produced by `<FUNCTION_NAME> = require './<slug>'`, and the
# function invoked inside each test. Matches the `property` in canonical-data.
FUNCTION_NAME = "gamestate"

# The three "Ongoing games" cases keep their historically shorter test names
# instead of the fuller canonical descriptions ("Ongoing game: one move in").
_DESCRIPTION_OVERRIDES = {
    "4d93f15c-0c40-43d6-b966-418b040012a9": "One move in",
    "c407ae32-4c44-4989-b124-2890cf531f19": "Two moves in",
    "199b7a8d-e2b6-4526-a85e-78b416e7a8a9": "Five moves in",
}


def describe(case):
    """Optional engine hook: the test name for a case (defaults to canonical)."""
    return _DESCRIPTION_OVERRIDES.get(case["uuid"], case["description"])


def render_body(case):
    """Return the CoffeeScript lines forming one test's body.

    The engine writes these indented under the `it '<description>', ->` line,
    so they are returned without leading indentation.
    """
    board = case["input"]["board"]
    call = f"{FUNCTION_NAME} board"
    lines = [f"board = {coffee_string_array(board)}"]

    expected = case["expected"]
    if isinstance(expected, dict) and "error" in expected:
        message = coffee_string(expected["error"])
        lines.append(f"expect(-> {call}).toThrow new Error {message}")
    else:
        lines.append(f"expect({call}).toEqual {coffee_string(expected)}")

    return lines
