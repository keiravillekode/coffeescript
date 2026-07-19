# Test generator

Generates a practice exercise's `*.spec.coffee` from the upstream
`canonical-data.json`, honoring the exercise's `.meta/tests.toml` (case order,
`include = false`, and `reimplements`).

## Usage

Run from the track root (needs Python 3.11+ for `tomllib`):

```sh
python3 test-generator/generate.py state-of-tic-tac-toe          # write the spec file
python3 test-generator/generate.py state-of-tic-tac-toe --stdout # print instead of writing
python3 test-generator/generate.py state-of-tic-tac-toe --check  # CI guard: diff vs on-disk, non-zero if stale
```

`canonical-data.json` is read from the `configlet` cache (populate it with
`bin/configlet sync`) or a sibling `problem-specifications` checkout; override
with `--canonical-data <path>`.

## Layout

- `generate.py` — generic engine. Reads the track `config.json`, `tests.toml`
  and `canonical-data.json`; handles ordering/inclusion, the `describe`
  scaffolding and `it`/`xit`. Knows nothing about any specific exercise.
- `coffee.py` — shared helpers for rendering CoffeeScript string/array literals.
- `exercises/<slug_with_underscores>.py` — everything specific to one exercise.

## Adding an exercise

Create `exercises/<slug_with_underscores>.py` defining:

- `FUNCTION_NAME` — the name bound by the generated `require` line and called in
  each test (usually the case `property`).
- `render_body(case)` — return the CoffeeScript lines for one test's body
  (the engine indents them under `it '<description>', ->`). Use the case's
  `input` and `expected`; a `{"error": ...}` expected typically renders as
  `expect(-> ...).toThrow new Error '...'`.

See `exercises/state_of_tic_tac_toe.py` for a worked example.
