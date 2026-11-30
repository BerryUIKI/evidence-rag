"""The agent loop and its pluggable memory (ADR-005).

This is the file ADR-005 exists for. Two constraints shape it:

- **SPEC §8, C-4:** No-State and B9 must share one implementation, differing by a
  config flag. If the ablation and the baseline are separate codebases the
  comparison measures implementation drift.
- **SPEC §12 Gate 4, C-5:** No-State must be derivable from the definition by
  setting a flag.

The design that satisfies both:

1. **One loop.** B7, B9, B10 and B11 are configurations, never subclasses.
2. **Memory is a narrow contract — `render()` — with two implementations that
   share no supertype beyond it.** A `ScratchpadMemory` has no `gaps()` method to
   return an empty list from, so B9 cannot accidentally use structured state.
   The absence is structural, which is what ADR-005 criterion 4 demands.
3. **Capabilities are a declared set that generates the tool list.** A condition
   without `structured_evidence_state` is never given that tool, rather than being
   given it and refusing. The model cannot select what it cannot see.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Callable, Protocol

from evidence_rag.core.types import ScoredDocid


# ---------------------------------------------------------------------------
# Capabilities
# ---------------------------------------------------------------------------

# The five selecting actions, from retrieval_action_spec.md, plus the
# capabilities that are not actions. Exactly the enum of configs/schema.json
# tools.available (D-008).
ACTIONS = (
    "retrieve_subquestion",
    "rewrite_query",
    "broaden_scope",
    "independent_source",
    "investigate_contradiction",
)
CAPABILITIES = ("search", "scratchpad", "structured_evidence_state",
                "dedup_blacklist", "source_metadata")


@dataclass(frozen=True)
class CapabilitySet:
    """What a condition may do. The tool list handed to the model is generated
    from this, so an absent capability is absent at the point of choice."""

    names: frozenset[str]

    @classmethod
    def of(cls, *names: str) -> "CapabilitySet":
        unknown = set(names) - set(ACTIONS) - set(CAPABILITIES)
        if unknown:
            raise ValueError(f"unknown capabilities: {sorted(unknown)}")
        return cls(frozenset(names))

    def __contains__(self, name: str) -> bool:
        return name in self.names

    def has(self, name: str) -> bool:
        return name in self.names

    def selecting_actions(self) -> list[str]:
        return [a for a in ACTIONS if a in self.names]


# ---------------------------------------------------------------------------
# Memory
# ---------------------------------------------------------------------------


class Memory(Protocol):
    """The whole contract. Deliberately one method wide.

    A wider protocol would let a condition satisfy it with empty implementations
    and thereby possess a capability it was supposed to lack — ADR-005.
    """

    def observe(self, step: int, query: str, hits: list[ScoredDocid],
                texts: dict[str, str]) -> None: ...

    def render(self) -> str: ...


@dataclass
class ScratchpadMemory:
    """B9 and B10's memory: an unstructured running note.

    It records what was searched and what came back, in prose. It has no notion
    of subquestions, gaps, coverage or budget — those are the structured state's
    job, and this class does not have the methods to express them.
    """

    max_chars: int = 8000
    entries: list[str] = field(default_factory=list)

    def observe(self, step: int, query: str, hits: list[ScoredDocid],
                texts: dict[str, str]) -> None:
        titles = []
        for hit in hits:
            text = texts.get(hit.docid, "")
            head = text.splitlines()[0][:120] if text else ""
            titles.append(f"{hit.docid}: {head}")
        self.entries.append(
            f"[step {step}] searched: {query}\n  found: " + "; ".join(titles)
        )
        # Truncate from the front: the recent search is what the next decision
        # depends on. ADR-005 records that the size-matching question here is a
        # research parameter (Q-06), not an architectural one.
        blob = "\n".join(self.entries)
        if len(blob) > self.max_chars:
            blob = blob[-self.max_chars:]
            self.entries = [blob]

    def render(self) -> str:
        return "\n".join(self.entries)


@dataclass
class DedupMemory(ScratchpadMemory):
    """B10: the scratchpad plus one rule — never re-retrieve a seen docid.

    **This is not "B9 with a smarter prompt."** The rule is enforced in the loop,
    below, by filtering returned docids against `seen` before they reach the
    model. That is what makes B10 the trivial control SPEC §7 requires: no
    planner, no gap detector, no state schema, one set.

    ADR-010's note applies: `stop.reason == "no_new_documents"` will be common
    for this condition, and that is a diagnostic rather than a defect.
    """

    seen: set[str] = field(default_factory=set)

    def observe(self, step: int, query: str, hits: list[ScoredDocid],
                texts: dict[str, str]) -> None:
        super().observe(step, query, hits, texts)
        self.seen.update(h.docid for h in hits)


# ---------------------------------------------------------------------------
# Budget
# ---------------------------------------------------------------------------


@dataclass
class Budget:
    """Caps, checked in the loop and asserted at the retriever (ADR-006).

    `count_tokens` is not available offline, so the loop estimates input tokens
    from characters. ADR-006 states that the token cap is enforced on an estimate
    and records the limitation: a condition can exceed it slightly, and
    `budget_exceeded` catches that rather than pretending it cannot happen.
    """

    max_calls: int
    max_tokens: int
    calls_used: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    exceeded: bool = False

    def can_call(self) -> bool:
        return self.calls_used < self.max_calls and self.input_tokens < self.max_tokens

    def charge(self, input_tokens: int, output_tokens: int) -> None:
        self.calls_used += 1
        self.input_tokens += input_tokens
        self.output_tokens += output_tokens
        if self.calls_used > self.max_calls or self.input_tokens > self.max_tokens:
            self.exceeded = True


# ---------------------------------------------------------------------------
# Conditions
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Condition:
    """A configuration, not a class. Names map to the config schema's fields."""

    baseline_id: str
    variant_id: str = "full"
    memory_kind: str = "scratchpad"
    capabilities: CapabilitySet = field(default_factory=lambda: CapabilitySet.of())


def condition_from_config(cfg: dict) -> Condition:
    """Read a `configs/schema.json`-shaped condition into the loop's form."""
    cond = cfg["condition"]
    tools = frozenset(cfg["tools"]["available"])
    return Condition(
        baseline_id=cond["baseline_id"],
        variant_id=cond.get("variant_id", "full"),
        memory_kind="none" if "scratchpad" not in tools else
                    ("dedup" if "dedup_blacklist" in tools else "scratchpad"),
        capabilities=CapabilitySet(tools),
    )


# The four conditions the pilot needs, expressed as configurations rather than
# code paths. B9 and B10 differ by exactly one set membership.
PILOT_CONDITIONS = {
    "B9": Condition(
        baseline_id="B9",
        memory_kind="scratchpad",
        capabilities=CapabilitySet.of(
            "search", "scratchpad", "source_metadata", *ACTIONS
        ),
    ),
    "B10": Condition(
        baseline_id="B10",
        memory_kind="dedup",
        capabilities=CapabilitySet.of(
            "search", "scratchpad", "dedup_blacklist", "source_metadata", *ACTIONS
        ),
    ),
}


# ---------------------------------------------------------------------------
# The loop
# ---------------------------------------------------------------------------


@dataclass
class Step:
    step: int
    action: str
    query: str
    returned: list[str]
    new: list[str]


@dataclass
class RunResult:
    condition: str
    query_id: str
    final_docids: list[str]
    steps: list[Step]
    stop_reason: str
    calls_used: int
    input_tokens: int
    output_tokens: int
    budget_exceeded: bool
    answer: str | None = None


def make_memory(kind: str) -> Memory | None:
    if kind == "none":
        return None
    if kind == "scratchpad":
        return ScratchpadMemory()
    if kind == "dedup":
        return DedupMemory()
    raise ValueError(f"unknown memory kind: {kind}")


def run(
    *,
    condition: Condition,
    question: str,
    retriever: Callable[[str, int], list[ScoredDocid]],
    fetch_text: Callable[[list[str]], dict[str, str]],
    decide: Callable[[str, str, list[str]], str],
    budget: Budget,
    top_k: int = 5,
    max_rounds: int = 3,
) -> RunResult:
    """Execute one condition on one question.

    `decide` is the model call, injected so that the loop can be exercised
    without one. It receives (question, memory render, available actions) and
    returns the next query string, or the sentinel ``"STOP"``.

    The loop is identical for every condition. That is the point: B9 and B10
    differ only in whether returned docids are filtered against `seen`, which is
    one `if` on `condition.memory_kind`, not a code path.
    """
    memory = make_memory(condition.memory_kind)
    seen: set[str] = set()
    final: list[str] = []
    steps: list[Step] = []
    query = question
    stop_reason = "max_rounds_reached"

    for step in range(max_rounds):
        if not budget.can_call():
            stop_reason = "budget_exhausted"
            break

        hits = retriever(query, top_k)

        # B10's one rule. Applied *before* the model sees anything, so the
        # difference from B9 is in what the condition knows, not in how it
        # phrases things.
        if condition.memory_kind == "dedup":
            fresh = [h for h in hits if h.docid not in seen]
            if not fresh:
                stop_reason = "no_new_documents"
                steps.append(Step(step, "retrieve_subquestion", query,
                                  [h.docid for h in hits], []))
                break
            hits = fresh

        texts = fetch_text([h.docid for h in hits])
        seen.update(h.docid for h in hits)
        for h in hits:
            if h.docid not in final:
                final.append(h.docid)

        if memory:
            memory.observe(step, query, hits, texts)
        steps.append(Step(step, "retrieve_subquestion", query,
                          [h.docid for h in hits],
                          [h.docid for h in hits if h.docid not in
                           {d for s in steps for d in s.returned}]))

        budget.charge(
            input_tokens=sum(len(t) for t in texts.values()) // 4,
            output_tokens=0,
        )

        if not memory:
            stop_reason = "no_memory_single_pass"
            break

        decision = decide(question, memory.render(), condition.capabilities.selecting_actions())
        if decision.strip().upper() == "STOP":
            stop_reason = "model_requested_stop"
            break
        query = decision

    return RunResult(
        condition=f"{condition.baseline_id}/{condition.variant_id}",
        query_id="",
        final_docids=final,
        steps=steps,
        stop_reason=stop_reason,
        calls_used=budget.calls_used,
        input_tokens=budget.input_tokens,
        output_tokens=budget.output_tokens,
        budget_exceeded=budget.exceeded,
    )
