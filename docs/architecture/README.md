# Architecture decision brief and review

**The brief was the input. The review is done.**

> **Status: reviewed 2026-11-30.** Outcome record: [review.md](review.md).
> Ten decisions taken, recorded as [ADR-001 … ADR-010](adr/). The register below
> is preserved as it was written — with no recommendations — because it is the
> record of what the review had to weigh, and rewriting it after the fact would
> erase that.

---

## Status of the project

| Layer | State |
|---|---|
| Research specification | v1.1, reviewed and frozen (`docs/spec/v1.1-engineering-handoff.md`) |
| Research planning | Complete (`docs/research/`) |
| Result record format | Frozen at **1.1.0** (`schemas/per_query_result.json`) |
| Config format | Frozen (`configs/schema.json`) |
| **Architecture** | **Decided** — [review.md](review.md), [ADRs](adr/) |
| Code | **None** |

The two frozen schemas are the interface contract that implementation must
satisfy. They were written first precisely so that the architecture review had a
constraint to design against rather than a blank page — and the review then
changed one of them (adding `repeat_index`), which is what a review is for.

## What each file is

| File | Role |
|---|---|
| [review.md](review.md) | **The outcome.** Environment facts, cost model, per-decision reasoning, what changed |
| [adr/](adr/) | One record per decision: context, choice, consequences, what it forecloses |
| `decision_register.md` | The input: A-01 … A-10 with options and criteria, **no recommendations** |
| `constraints.md` | Hard requirements from the specification. Violation invalidates results |
| `open_questions.md` | Q-01 … Q-08: gaps in the spec that block design |
| `invariants.md` | Runtime properties, written to become tests |

Read `review.md` first if you want the answer; read `decision_register.md` first
if you want to know why the question was hard.

## How the brief was used

1. Read `constraints.md` — non-negotiable, and a violation means the experiment
   is invalid rather than awkward.
2. Read `decision_register.md` — each entry states the options and the criteria.
   The criteria are the point; without them the decision becomes taste.
3. Read `open_questions.md` — the spec gaps the architecture cannot proceed
   without.
4. Decide, and record the reasoning and what it forecloses. Which is what
   `review.md` and the ADRs do.

`invariants.md` is the bridge from decisions to tests: each invariant should
become a runtime assertion.

## What the brief deliberately lacked, and why

- **No recommended architecture.** Naming a preference in the brief would have
  prejudged the review, which is the thing the brief existed to avoid. The
  preference lives in `review.md`.
- **No implementation task breakdown.** A breakdown before A-05 is settled would
  be designed to be rewritten.
- **No estimates.** The options differed by more than a factor of two in build
  effort, and that was a dimension for the review to weigh rather than a number
  for the brief to supply. The review supplied it: the cost model in
  `review.md` is the number the brief would not guess.
