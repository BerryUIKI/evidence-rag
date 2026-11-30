"""The validity test for ADR-005's central claim.

    ./.venv/Scripts/python.exe -m pytest evidence_rag/tests/ -q
    # or, without pytest:
    ./.venv/Scripts/python.exe evidence_rag/tests/test_loop_contract.py

WHY THESE TESTS EXIST
---------------------
SPEC §8 and §12 Gate 4 require that No-State be derivable from the definition by
a flag, and that it share one implementation with B9. That is a claim about code,
and a claim about code that is not tested is a claim about intention.

ADR-005 named the specific risk: if the memory contract is wide, B9 can satisfy it
with empty implementations and thereby *possess* the structured-state capability
while nominally lacking it. The test below asserts the absence structurally.

Every test here runs without a model, because `run()` takes the decision function
as a parameter. That is not a convenience — it is what makes the loop's contract
checkable before there is money to spend on calls.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evidence_rag.core.loop import (  # noqa: E402
    ACTIONS,
    Budget,
    CapabilitySet,
    Condition,
    DedupMemory,
    PILOT_CONDITIONS,
    ScratchpadMemory,
    make_memory,
    run,
)
from evidence_rag.core.types import ScoredDocid  # noqa: E402


def _retriever(docs: list[str]):
    """A deterministic stand-in: returns the same docids every call."""

    def search(query: str, k: int) -> list[ScoredDocid]:
        return [ScoredDocid(d, 1.0 - i / 100) for i, d in enumerate(docs[:k])]

    return search


def _fetch(ids: list[str]) -> dict[str, str]:
    return {i: f"Title {i}\nbody text" for i in ids}


def _always_continue(question: str, memory: str, actions: list[str]) -> str:
    return question + " more"


def _always_stop(question: str, memory: str, actions: list[str]) -> str:
    return "STOP"


# ---------------------------------------------------------------------------


def test_b9_memory_has_no_structured_methods():
    """The absence is the point. If this fails, ADR-005 is not satisfied."""
    mem = make_memory("scratchpad")
    assert isinstance(mem, ScratchpadMemory)
    for forbidden in ("gaps", "subquestions", "coverage", "self_assessed_coverage",
                      "contradictions", "unresolved_gaps"):
        assert not hasattr(mem, forbidden), (
            f"B9's memory exposes {forbidden!r}; the structured-state capability "
            "is reachable from a condition that must not have it (ADR-005)"
        )


def test_b9_and_b10_differ_by_one_capability():
    """SPEC §7: B10 is B9 plus one rule. If this drifts, the control is invalid."""
    b9 = PILOT_CONDITIONS["B9"].capabilities.names
    b10 = PILOT_CONDITIONS["B10"].capabilities.names
    assert b10 - b9 == {"dedup_blacklist"}
    assert b9 - b10 == set()


def test_b9_and_b10_hold_the_full_action_space():
    """Criterion from ADR-005: withholding an action from B9 would measure tool
    access as well as structure, which SPEC §14.4 forbids."""
    for cond in PILOT_CONDITIONS.values():
        for action in ACTIONS:
            assert cond.capabilities.has(action), (
                f"{cond.baseline_id} lacks {action}; the comparison would "
                "differ in tool access as well as in structure"
            )


def test_dedup_blocks_repeats_and_b9_does_not():
    """B10's single rule, verified end to end through the loop."""
    budget = Budget(max_calls=3, max_tokens=10**6)

    b9 = run(condition=PILOT_CONDITIONS["B9"], question="q",
             retriever=_retriever(["a", "b", "c", "d", "e"]),
             fetch_text=_fetch, decide=_always_continue, budget=budget, max_rounds=3)

    budget10 = Budget(max_calls=3, max_tokens=10**6)
    b10 = run(condition=PILOT_CONDITIONS["B10"], question="q",
              retriever=_retriever(["a", "b", "c", "d", "e"]),
              fetch_text=_fetch, decide=_always_continue, budget=budget10, max_rounds=3)

    # B9 re-retrieves the same documents; its event history keeps the repeats
    # (schemas/README.md: that is what makes duplicate rate computable).
    assert len(b9.steps) == 3
    assert all(len(s.returned) == 5 for s in b9.steps)

    # B10 sees nothing new after the first round and stops.
    assert b10.stop_reason == "no_new_documents"
    assert len(b10.steps) == 2  # one productive round, then the empty one


def test_budget_stops_the_loop():
    budget = Budget(max_calls=1, max_tokens=10**6)
    result = run(condition=PILOT_CONDITIONS["B9"], question="q",
                 retriever=_retriever(["a", "b"]), fetch_text=_fetch,
                 decide=_always_continue, budget=budget, max_rounds=5)
    assert result.stop_reason == "budget_exhausted"
    assert result.calls_used == 1


def test_model_stop_is_recorded():
    budget = Budget(max_calls=5, max_tokens=10**6)
    result = run(condition=PILOT_CONDITIONS["B9"], question="q",
                 retriever=_retriever(["a", "b"]), fetch_text=_fetch,
                 decide=_always_stop, budget=budget, max_rounds=5)
    assert result.stop_reason == "model_requested_stop"


def test_capability_set_rejects_unknown_names():
    try:
        CapabilitySet.of("search", "telepathy")
    except ValueError as exc:
        assert "telepathy" in str(exc)
    else:
        raise AssertionError("CapabilitySet accepted an unknown capability")


def test_no_state_derivable_by_flag():
    """Gate 4's requirement: the unstructured counterpart comes from a flag, not
    from a second implementation. Here it is `memory_kind`."""
    with_memory = Condition(baseline_id="B9", memory_kind="scratchpad")
    without = Condition(baseline_id="B9", variant_id="No-State", memory_kind="none")
    assert make_memory(with_memory.memory_kind) is not None
    assert make_memory(without.memory_kind) is None


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"  PASS  {name}")
            except AssertionError as exc:
                failures += 1
                print(f"  FAIL  {name}: {exc}")
    print(f"\n{failures} failure(s)")
    sys.exit(1 if failures else 0)
