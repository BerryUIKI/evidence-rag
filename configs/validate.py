"""Validate experiment configs and check that a comparison family is fair.

Run from the repository root:

    python configs/validate.py                                  # bundled examples
    python configs/validate.py configs/my_condition.json        # one or more files

Two jobs, deliberately separate:

1. VALIDATE each config against configs/schema.json.
2. CHECK EQUIVALENCE across each comparison_family, against the requirements
   of spec section 7.1. A family whose members differ in model, corpus,
   retriever, reranker, context window, budget or tool access is reported as
   unfair, because those are exactly the confounds section 14.4 forbids
   attributing to the method.

Exit code is 0 only when every config validates, the invalid fixture is
rejected, and no family has an undeclared equivalence deviation.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

SCHEMA_PATH = Path(__file__).with_name("schema.json")
EXAMPLES_DIR = Path(__file__).with_name("examples")

# The equality surface of spec section 7.1, as dotted paths. A path listed here
# must be identical across every member of a comparison family, unless that
# member declares an override for it.
#
# Prompt.version is deliberately absent: B9 and ESAR differ in prompt by
# construction, and that difference is the intervention rather than a confound.
# condition and output are absent for the obvious reason that they must differ.
#
# tools.available is also absent. Section 7.1 does require equivalent tool
# access, but the tool set is precisely where the intervention lives: B10 adds
# a blacklist, B11 adds a structured state. Equality is therefore the wrong
# test, and the tool comparison is done pairwise below, where a capability that
# is not one of the declared interventions is still reported as unfair.
EQUIVALENCE_FIELDS = [
    "dataset.id",
    "dataset.version",
    "dataset.split",
    "corpus.id",
    "corpus.version",
    "model.provider",
    "model.name",
    "model.version",
    "model.context_window",
    "model.params",
    "retriever.type",
    "retriever.id",
    "retriever.top_k",
    "retriever.config_hash",
    "reranker.enabled",
    "reranker.id",
    "reranker.config_hash",
    "budget.max_retrieval_calls",
    "budget.max_input_tokens",
    "budget.max_output_tokens",
    "budget.max_rounds",
    "execution.repeats",
    "tools.source_metadata_fields",
    "evaluation.config_id",
]


def dig(config: dict, dotted: str):
    """Return the value at a dotted path, or a sentinel when absent."""
    node = config
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return _MISSING
        node = node[part]
    return node


class _Missing:
    def __repr__(self) -> str:
        return "<absent>"


_MISSING = _Missing()


def load_validator() -> Draft202012Validator:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def validate_configs(validator: Draft202012Validator, paths: list[Path]) -> tuple[list[dict], bool]:
    """Validate each config. Returns the valid ones and an overall success flag."""
    valid: list[dict] = []
    ok = True
    for path in paths:
        config = json.loads(path.read_text(encoding="utf-8"))
        error = best_match(validator.iter_errors(config))
        if error is None:
            print(f"  PASS  {path.name}")
            valid.append(config)
        else:
            ok = False
            location = "/".join(str(part) for part in error.absolute_path) or "<root>"
            print(f"  FAIL  {path.name}")
            print(f"        at {location}: {error.message}")
    return valid, ok


def check_invalid_fixture(validator: Draft202012Validator) -> bool:
    paths = sorted(EXAMPLES_DIR.glob("invalid_*.json"))
    if not paths:
        print("No invalid_*.json fixtures found; skipping the negative check.")
        return True

    all_good = True
    for path in paths:
        document = json.loads(path.read_text(encoding="utf-8"))
        config = document.get("config", document)
        errors = list(validator.iter_errors(config))
        if not errors:
            print(f"  FAIL  {path.name}: schema accepted a config it must reject")
            all_good = False
            continue

        reported = {
            "/".join(str(part) for part in error.absolute_path) or "<root>"
            for error in errors
        }
        print(f"  PASS  {path.name}: rejected with {len(errors)} violation(s)")

        def related(field: str, location: str) -> bool:
            return (
                location == field
                or location.startswith(field + "/")
                or field.startswith(location + "/")
            )

        for declared in document.get("expected_violations", []):
            field = declared.split(":", 1)[0].strip()
            matched = any(related(field, location) for location in reported)
            if field == "unexpected_section":
                matched = "<root>" in reported
            if not matched:
                print(f"        MISSING expected violation on '{field}'")
                all_good = False
    return all_good


def check_equivalence(configs: list[dict]) -> bool:
    """Group by comparison_family and report deviations from section 7.1."""
    families: dict[str, list[dict]] = {}
    for config in configs:
        families.setdefault(config["comparison_family"], []).append(config)

    if not families:
        return True

    all_fair = True
    for family, members in sorted(families.items()):
        print(f"\n  family '{family}' - {len(members)} condition(s): "
              + ", ".join(m["name"] for m in members))

        if len(members) < 2:
            print("    no comparison possible: only one condition in this family")
            continue

        declared = {
            (m["name"], override["field"])
            for m in members
            for override in m.get("equivalence_overrides", [])
        }

        for field in EQUIVALENCE_FIELDS:
            values = {m["name"]: dig(m, field) for m in members}
            distinct = {json.dumps(v, sort_keys=True) for v in values.values()}

            if len(distinct) <= 1:
                continue

            # A deviation is tolerated only if every member that differs from
            # the majority has declared an override for exactly this field.
            counts: dict[str, int] = {}
            for rendered in (json.dumps(v, sort_keys=True) for v in values.values()):
                counts[rendered] = counts.get(rendered, 0) + 1
            majority = max(counts, key=counts.get)

            unresolved = []
            for name, value in values.items():
                if json.dumps(value, sort_keys=True) == majority:
                    continue
                if (name, field) not in declared:
                    unresolved.append((name, value))

            if unresolved:
                all_fair = False
                print(f"    UNFAIR  {field}")
                for name, value in unresolved:
                    print(f"            {name}: {value!r} (no override declared)")
            else:
                print(f"    override  {field}  -- declared and tolerated")

        for left, right in combinations(members, 2):
            left_tools = set(left["tools"]["available"])
            right_tools = set(right["tools"]["available"])
            extra_left = left_tools - right_tools
            extra_right = right_tools - left_tools
            if extra_left or extra_right:
                # Tool differences are legitimate when they are the
                # intervention (structured state, scratchpad, dedup blacklist)
                # and illegitimate when they are capability the other condition
                # was denied. Only the latter is reported.
                intervention = {"scratchpad", "structured_evidence_state", "dedup_blacklist"}
                unfair_left = extra_left - intervention
                unfair_right = extra_right - intervention
                if unfair_left or unfair_right:
                    all_fair = False
                    print(f"    UNFAIR  tools.available between {left['name']} and {right['name']}")
                    if unfair_left:
                        print(f"            only {left['name']} has: {sorted(unfair_left)}")
                    if unfair_right:
                        print(f"            only {right['name']} has: {sorted(unfair_right)}")
                else:
                    print(f"    intervention  tools differ between {left['name']} and {right['name']}"
                          f" by {sorted(extra_left | extra_right)}  -- this is the intervention")

    return all_fair


def main(argv: list[str]) -> int:
    validator = load_validator()
    paths = [Path(a) for a in argv[1:]] or sorted(EXAMPLES_DIR.glob("*.json"))
    paths = [p for p in paths if not p.name.startswith("invalid_")]

    print("Schema validation")
    valid, schema_ok = validate_configs(validator, paths)

    print("\nNegative checks")
    negative_ok = check_invalid_fixture(validator)

    print("\nEquivalence (spec section 7.1)")
    fair = check_equivalence(valid)

    print()
    if schema_ok and negative_ok and fair:
        print(f"{len(valid)} config(s) valid; comparison families are fair.")
        return 0
    if not (schema_ok and negative_ok):
        print("Configuration errors above must be fixed before any run.")
    if not fair:
        print("Undeclared deviations above make the comparison unfair.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
