# ADR-005 — One loop, memory as a strategy, capabilities as declared sets

**Status:** Accepted
**Date:** 2026-11-30
**Decides:** A-05, and the mechanism for Q-02 and Q-06
**Satisfies:** C-4, C-5

## Context

**This is the decision the review exists for.** SPEC §8 requires No-State and B9
to share one implementation differing by a config flag. SPEC §12 Gate 4 requires
that No-State be derivable from the definition by setting a flag. `constraints.md`
C-4 and C-5 state the same requirement twice, from two directions.

The register's criterion 4 was the subtle one:

> *Does the loop make it possible for B9 to use the structured state by accident?
> If the memory strategy interface exposes `gaps()` and B9's scratchpad returns
> an empty list, B9 technically has the capability and the comparison is
> muddied.*

## Decision

**Three separate mechanisms, deliberately not merged.**

### 1. The loop is one function

```
loop(question, retriever, memory: MemoryStrategy, caps: CapabilitySet,
     budget: Budget, config) -> RunResult
```

No condition subclasses the loop. B7, B9, B10, B11 are four configurations.

### 2. Memory is a strategy — two implementations, no shared supertype

```
ScratchpadMemory:        append(text)  →  render() -> str
StructuredEvidenceState: apply(action, evidence)  →  render_for_prompt() -> str
```

These two share **no interface above a single `render()` method**. The
deliberate consequence: B9's memory implementation **has no `gaps()` method to
return an empty list from.** The absence is structural, which is what criteria 4
demands. There is no `MemoryStrategy` protocol with a wide surface and two
partial implementations — there is a narrow `render()` contract and two classes
that happen to satisfy it.

### 3. Capabilities are a declared set, checked at use

```
CapabilitySet ⊂ {search, retrieve_subquestion, rewrite_query, broaden_scope,
                 independent_source, investigate_contradiction,
                 dedup_blacklist, scratchpad, structured_evidence_state,
                 source_metadata}
```

Tool definitions are **generated from the set**, so a condition without
`structured_evidence_state` is literally never given that tool. The model cannot
select what is not in its tool list. This is stronger than a runtime check: it
removes the option rather than rejecting it.

## How the four conditions map

| | memory | capability set | budget policy |
|---|---|---|---|
| B7 | none | `{search, source_metadata}` | fixed rounds, same query |
| B9 | `ScratchpadMemory` | + `scratchpad`, five actions | until cap or model stops |
| B10 | `ScratchpadMemory` | B9 + `dedup_blacklist` | same |
| B11 | `StructuredEvidenceState` | B10's − `dedup_blacklist` + `structured_evidence_state` | same, plus a sufficiency stop |
| No-State | `ScratchpadMemory` | **identical to B9** | identical to B11 except stopping |

**No-State is B9.** Not "B9-like": the same memory class, the same capability
set, the same loop. The only difference is the stopping policy and the prompt. If
No-State required a separate implementation, C-4 would be failed regardless of how
elegant the design looked.

## Q-02 (dedup for non-B10 conditions) — the mechanism, not the answer

The loop deduplicates at **context assembly** for every condition, controlled by
a single config flag. What that flag is set to for each condition is a research
decision (`DECISIONS.md`, Week 3), not an architectural one.

The mechanism exists so the question is answerable. `open_questions.md` Q-02
records why the answer matters: if every condition dedups in context, B10's
difference is only in *querying*, not in *what the model sees*.

## Q-06 (scratchpad size) — exposed, not decided

`ScratchpadMemory(capacity_tokens)` is a constructor parameter and a config
field. How it is matched to the evidence state's size is a research parameter,
and `open_questions.md` Q-06 lists four candidate measures without choosing one.

What the architecture guarantees is that the value is **recorded per condition**
and therefore auditable after the fact. A confound that is written down can be
argued about; one buried in code cannot.

## Consequences

**Positive.** C-4 and C-5 are satisfied by construction, not by discipline.

**Positive.** Adding an ablation is adding a config. Nothing is forked.

**Negative.** The loop must be general enough to express B7 — which does not
adapt — from day one. A loop written for B11 and retrofitted for B7 would need a
special case; this one treats "fixed rounds" as a budget policy.

**Negative, and the one to watch.** `ScratchpadMemory.render()` and
`StructuredEvidenceState.render_for_prompt()` both produce a string. That means
the **only** thing B9 and B11 share at runtime is what reaches the prompt — which
is correct for the comparison and also means a bug in the state's rendering is
indistinguishable from B9 behaving well. The No-State ablation is the only test
that catches it, and it is a blunt one. Recorded in
`docs/architecture/invariants.md` under "invariants conspicuously absent".

**Foreclosed.** A condition that needs a differently shaped loop — for example one
that retrieves before reading the question. None of B0–B11 does.

## Open risk

Q-01's naming hazard lives here. `StructuredEvidenceState` exposes
`self_assessed_coverage`; the evaluation metric `gold_relative_coverage` is
computed downstream from docids in the record and never enters the loop. The
schema field is still named `source_coverage` in v0 and is renamed to
`self_assessed_coverage` before implementation, per `evidence_state_semantics.md`.

That rename is not cosmetic. It is the difference between the policy optimising a
belief and the report measuring a fact.
