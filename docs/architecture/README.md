# Architecture decision brief

**This is not an architecture review. It is the input to one.**

No architecture has been chosen, and nothing in this repository presumes one.
What follows is the list of decisions that review has to make, each with the
options, the criteria that distinguish them, and what the specification already
fixes versus what it leaves open.

---

## Status of the project

| Layer | State |
|---|---|
| Research specification | v1.1, reviewed and frozen (`docs/spec/v1.1-engineering-handoff.md`) |
| Research planning | Complete (`docs/research/`) |
| Result record format | Frozen (`schemas/per_query_result.json`) |
| Config format | Frozen (`configs/schema.json`) |
| **Architecture** | **Undecided** |
| Code | **None** |

The two frozen schemas are the interface contract that implementation must
satisfy. They were written first precisely so that the architecture review has a
constraint to design against rather than a blank page.

## How to use this brief

1. Read `constraints.md` first. Those are non-negotiable — they come from the
   specification and a violation means the experiment is invalid, not merely
   awkward.
2. Read `decision_register.md`. Each entry states the options and the criteria.
   **The criteria are the point**; without them the decision becomes taste.
3. Read `open_questions.md`. These are questions the specification does not
   answer and the architecture cannot proceed without.
4. Decide. Record each decision in `DECISIONS.md` with the reasoning and what it
   forecloses.

`invariants.md` is the bridge from the decisions to tests: each invariant should
becomable a runtime assertion.

## What is deliberately missing

- **No recommended architecture.** Naming a recommendation here would prejudge
  the review, which is the thing this brief exists to avoid.
- **No implementation task breakdown.** Per-DECISIONS D-002, the implementation
  tree is deferred, and a task breakdown before A-05 is settled would be
  designed to be rewritten.
- **No estimates.** The options differ by more than a factor of two in build
  effort, and that is a dimension the review should weigh rather than a number
  this brief should supply.

## Files

| File | Contents |
|---|---|
| `constraints.md` | Hard requirements from the specification. Violation invalidates results |
| `decision_register.md` | A-01 … A-10: what must be decided, options, criteria |
| `open_questions.md` | Q-01 … Q-08: gaps in the spec that block design |
| `invariants.md` | Properties that must hold at runtime, written to become tests |
