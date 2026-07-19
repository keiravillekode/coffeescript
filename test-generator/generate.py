#!/usr/bin/env python3
"""Generate a jasmine-node ``*.spec.coffee`` file for a practice exercise.

This is the generic engine. It knows nothing about any particular exercise; it
reads the shared inputs (the track ``config.json``, the exercise's
``tests.toml`` and the upstream ``canonical-data.json``) and delegates the
rendering of each individual test case to a per-exercise module under
``test-generator/exercises/<slug_with_underscores>.py``.

Example:
    python3 test-generator/generate.py state-of-tic-tac-toe          # write the spec
    python3 test-generator/generate.py state-of-tic-tac-toe --stdout # print instead
    python3 test-generator/generate.py state-of-tic-tac-toe --check  # diff vs on disk
"""

import argparse
import difflib
import importlib
import json
import sys
import tomllib
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
# The generator lives at the track root, so the track root is its parent.
DEFAULT_TRACK_DIR = SCRIPT_DIR.parent


def load_track_exercise(track_dir, slug):
    """Return the track config entry for ``slug`` (has the human-readable name)."""
    config = json.loads((track_dir / "config.json").read_text())
    for entry in config["exercises"]["practice"]:
        if entry["slug"] == slug:
            return entry
    raise SystemExit(f"error: '{slug}' is not a practice exercise in config.json")


def find_canonical_data(slug, override):
    """Locate ``canonical-data.json`` for ``slug``.

    Search order: an explicit ``--canonical-data`` path, then the configlet
    cache, then a ``problem-specifications`` checkout beside the track.
    """
    if override:
        path = Path(override)
        if not path.is_file():
            raise SystemExit(f"error: --canonical-data not found: {path}")
        return path

    candidates = [
        Path.home()
        / ".cache/exercism/configlet/problem-specifications/exercises"
        / slug
        / "canonical-data.json",
        DEFAULT_TRACK_DIR.parent
        / "problem-specifications/exercises"
        / slug
        / "canonical-data.json",
    ]
    for path in candidates:
        if path.is_file():
            return path

    searched = "\n  ".join(str(c) for c in candidates)
    raise SystemExit(
        "error: could not find canonical-data.json. Run `configlet sync` first, "
        f"or pass --canonical-data.\nSearched:\n  {searched}"
    )


def flatten_cases(cases, group=None, top_level=True):
    """Flatten the canonical case tree into a uuid -> case map.

    Each leaf case gets a ``_group`` key holding the description of the
    outermost group it belongs to (``None`` if it sits at the root), so that
    grouped exercises can emit one nested ``describe`` block per group.
    """
    flat = {}
    for case in cases:
        if "cases" in case:
            # The outermost group defines the grouping; deeper nesting keeps it.
            child_group = case["description"] if top_level else group
            flat.update(flatten_cases(case["cases"], child_group, top_level=False))
        else:
            leaf = dict(case, _group=group)
            flat[leaf["uuid"]] = leaf
    return flat


def selected_cases(tests_toml_path, cases_by_uuid):
    """Yield the canonical cases to emit, in ``tests.toml`` order.

    A case is skipped when ``tests.toml`` marks it ``include = false`` (this is
    how ``reimplements`` works: the superseded case is excluded and its
    replacement is listed separately).
    """
    with tests_toml_path.open("rb") as handle:
        tests = tomllib.load(handle)

    for uuid, meta in tests.items():
        if isinstance(meta, dict) and meta.get("include") is False:
            continue
        case = cases_by_uuid.get(uuid)
        if case is not None:
            yield case


def load_renderer(slug):
    """Import the per-exercise renderer module for ``slug``."""
    module_name = f"exercises.{slug.replace('-', '_')}"
    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    try:
        return importlib.import_module(module_name)
    except ModuleNotFoundError as error:
        # A missing renderer for this exercise, vs. a bug inside the renderer.
        if error.name == module_name:
            raise SystemExit(
                f"error: no renderer for '{slug}'. Create "
                f"test-generator/exercises/{slug.replace('-', '_')}.py"
            )
        raise


def group_cases(cases):
    """Bucket cases by their ``_group``, preserving first-seen group order."""
    groups = {}
    for case in cases:
        groups.setdefault(case.get("_group"), []).append(case)
    return groups


def render_spec(name, slug, cases, renderer):
    """Assemble the full ``*.spec.coffee`` file as a string."""
    from coffee import coffee_string

    # A renderer may override test names via an optional `describe(case)` hook;
    # otherwise the canonical description is used verbatim.
    describe_case = getattr(renderer, "describe", lambda case: case["description"])
    grouped = getattr(renderer, "GROUPED", False)

    lines = [
        f"{renderer.FUNCTION_NAME} = require './{slug}'",
        "",
        f"describe {coffee_string(name)}, ->",
    ]
    # `state` carries mutable emit state: is the first test still pending (it vs
    # xit), and was the previous line a `describe ... ->` opener (no blank after).
    state = {"first_test": True, "after_open": True}

    # A renderer may declare shared setup lines (e.g. `bob = new Bob()`) that go
    # inside the `describe` block, before the tests. They keep `after_open` set,
    # so the first test that follows is not preceded by a blank line.
    for setup_line in getattr(renderer, "SETUP_LINES", []):
        lines.append(f"  {setup_line}")

    def emit_test(case, depth):
        if not state["after_open"]:
            lines.append("")  # blank line separating successive test blocks
        keyword = "it" if state["first_test"] else "xit"
        state["first_test"] = False
        state["after_open"] = False
        indent = "  " * depth
        lines.append(f"{indent}{keyword} {coffee_string(describe_case(case))}, ->")
        body_indent = indent + "  "
        for body_line in renderer.render_body(case):
            lines.append(f"{body_indent}{body_line}" if body_line else "")

    if grouped:
        for group, group_cases_list in group_cases(cases).items():
            if group is not None:
                if not state["after_open"]:
                    lines.append("")  # blank line before a new group's describe
                lines.append(f"  describe {coffee_string(group)}, ->")
                state["after_open"] = True
            depth = 2 if group is not None else 1
            for case in group_cases_list:
                emit_test(case, depth)
    else:
        for case in cases:
            emit_test(case, depth=1)

    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("slug", help="exercise slug, e.g. state-of-tic-tac-toe")
    parser.add_argument(
        "--track-dir", type=Path, default=DEFAULT_TRACK_DIR, help="track root"
    )
    parser.add_argument(
        "--canonical-data", help="path to canonical-data.json (overrides the search)"
    )
    output = parser.add_mutually_exclusive_group()
    output.add_argument(
        "--stdout", action="store_true", help="print the spec instead of writing it"
    )
    output.add_argument(
        "--check",
        action="store_true",
        help="exit non-zero (and show a diff) if the on-disk spec differs",
    )
    args = parser.parse_args(argv)

    track_dir = args.track_dir.resolve()
    entry = load_track_exercise(track_dir, args.slug)
    exercise_dir = track_dir / "exercises/practice" / args.slug

    canonical = json.loads(find_canonical_data(args.slug, args.canonical_data).read_text())
    cases_by_uuid = flatten_cases(canonical["cases"])
    cases = list(selected_cases(exercise_dir / ".meta/tests.toml", cases_by_uuid))
    if not cases:
        raise SystemExit(f"error: no included test cases found for '{args.slug}'")

    renderer = load_renderer(args.slug)
    spec = render_spec(entry["name"], args.slug, cases, renderer)

    test_file = exercise_dir / f"{args.slug}.spec.coffee"

    if args.stdout:
        sys.stdout.write(spec)
        return 0

    if args.check:
        current = test_file.read_text() if test_file.is_file() else ""
        if current == spec:
            print(f"{test_file.relative_to(track_dir)} is up to date")
            return 0
        diff = difflib.unified_diff(
            current.splitlines(keepends=True),
            spec.splitlines(keepends=True),
            fromfile=f"{test_file.name} (on disk)",
            tofile=f"{test_file.name} (generated)",
        )
        sys.stdout.writelines(diff)
        return 1

    test_file.write_text(spec)
    print(f"wrote {test_file.relative_to(track_dir)} ({len(cases)} test cases)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
