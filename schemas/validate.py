"""Validate records against schemas/per_query_result.json.

Run from the repository root:

    python schemas/validate.py                      # examples only
    python schemas/validate.py path/to/records.json # your own records
    python schemas/validate.py some.jsonl           # one record per line

Exit code is 0 when every record validates and every expected violation in the
invalid example is detected, 1 otherwise.

This script is deliberately dependency-light: jsonschema is the only import
beyond the standard library, and it reports the JSON path of each violation so
that a failing record can be fixed without guessing.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

SCHEMA_PATH = Path(__file__).with_name("per_query_result.json")
EXAMPLES_DIR = Path(__file__).with_name("examples")


def load_validator() -> Draft202012Validator:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def iter_records(path: Path):
    """Yield (record, label) from a .json (single record or list) or .jsonl file."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".jsonl":
        for lineno, line in enumerate(text.splitlines(), start=1):
            if line.strip():
                yield json.loads(line), f"{path.name}:{lineno}"
        return

    document = json.loads(text)
    if isinstance(document, list):
        for index, record in enumerate(document):
            yield record, f"{path.name}[{index}]"
    elif isinstance(document, dict) and "record" in document:
        # A fixture file that wraps the record alongside its expected violations.
        yield document["record"], path.name
    else:
        yield document, path.name


def validate_file(validator: Draft202012Validator, path: Path) -> tuple[int, int]:
    ok = failed = 0
    for record, label in iter_records(path):
        error = best_match(validator.iter_errors(record))
        if error is None:
            ok += 1
            print(f"  PASS  {label}")
        else:
            failed += 1
            location = "/".join(str(part) for part in error.absolute_path) or "<root>"
            print(f"  FAIL  {label}")
            print(f"        at {location}: {error.message}")
    return ok, failed


def check_invalid_fixture(validator: Draft202012Validator) -> bool:
    """Confirm the negative fixture is rejected, and that every declared
    violation is among the errors actually reported.

    A violation is located by taking every path component of each error's
    absolute path. Matching the whole path string is wrong: a missing required
    property reports at the *parent* object's path, so `judgement/judge_type`
    must match an error reported at `judgement`.
    """
    paths = sorted(EXAMPLES_DIR.glob("invalid_*.json"))
    if not paths:
        print("No invalid_*.json fixtures found; skipping the negative check.")
        return True

    all_good = True
    for path in paths:
        document = json.loads(path.read_text(encoding="utf-8"))
        record = document.get("record", document)
        errors = list(validator.iter_errors(record))

        if not errors:
            print(f"  FAIL  {path.name}: schema accepted a record it must reject")
            all_good = False
            continue

        reported_paths = {
            "/".join(str(part) for part in error.absolute_path) or "<root>"
            for error in errors
        }

        print(f"  PASS  {path.name}: rejected with {len(errors)} violation(s)")
        for location in sorted(reported_paths):
            print(f"        - {location}")

        for declared in document.get("expected_violations", []):
            field = declared.split(":", 1)[0].strip()
            # A declared path is satisfied when a reported path and the declared
            # path are the same, or one is a prefix of the other at a path
            # boundary. Both directions occur: a missing required property is
            # reported at its parent object (`judgement` for `judgement/judge_type`),
            # while a cross-field constraint on a container is reported at the
            # child that carries the offending value.
            def related(field: str, location: str) -> bool:
                return (
                    location == field
                    or location.startswith(field + "/")
                    or field.startswith(location + "/")
                )

            matched = any(related(field, location) for location in reported_paths)
            # A violation on the top-level object itself has an empty path.
            if field == "unknown_top_level_field":
                matched = "<root>" in reported_paths
            if not matched:
                print(f"        MISSING expected violation on '{field}'")
                all_good = False

    return all_good


def main(argv: list[str]) -> int:
    validator = load_validator()

    if len(argv) > 1:
        paths = [Path(argument) for argument in argv[1:]]
    else:
        paths = sorted(EXAMPLES_DIR.glob("valid_*.json"))

    if not paths:
        print("Nothing to validate.")
        return 1

    total_ok = total_failed = 0
    for path in paths:
        print(f"\n{path}")
        ok, failed = validate_file(validator, path)
        total_ok += ok
        total_failed += failed

    print("\nNegative checks")
    negative_ok = check_invalid_fixture(validator)

    print(f"\n{total_ok} record(s) valid, {total_failed} invalid")
    if total_failed or not negative_ok:
        return 1
    print("Schema behaves as intended.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
