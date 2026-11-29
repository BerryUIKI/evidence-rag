# self_rag — "Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: self_rag`)
**Access:** open (ICLR 2024 proceedings)
**Read:** not yet — `review_status: unread`
**Reviewer confidence:** none. Nothing below is from the paper.

> **This note is a skeleton.** It contains no mechanism claims. Fill it from
> the text before citing it.

## Role in this project, as fixed by SPEC

| Where | What SPEC says |
|---|---|
| §6 table | "Retrieval decisions and self-reflection" — relevance: "Adaptive retrieval comparison" |
| §7 | Baseline **B6** |

**Caveat carried by SPEC §7, which the review must honour:** Self-RAG may
require a specially trained model. Its model differences "must be explicitly
documented; do not present it as a perfectly controlled comparison against
prompt-only methods."

This is the one baseline in the plan whose fairness is already known to be
compromised. Two consequences:

1. `configs/examples/` has no Self-RAG config yet, and when one is written it
   will need an `equivalence_overrides` entry naming `model.version` with a
   reason. The reason must be substantive — the validator enforces a 20-character
   minimum specifically to reject "n/a".
2. Any table that includes B6 must mark it as a non-equivalent comparison.
   SPEC §14.4 forbids attributing to ESAR a gain that comes from a stronger or
   different model; the same discipline applies in reverse to a competitor run
   on a weaker one.

## What to establish when reading

- **Evidence representation:** what the reflection tokens encode, and whether
  anything persists across retrieval rounds or only within one generation.
- **Retrieval decisions:** what triggers a retrieval — a learned token, or a
  heuristic?
- **Stopping:** the paper's critique mechanism includes a notion of whether the
  output is supported. Whether that functions as a stopping criterion, or only
  as a post-hoc filter, decides how much of ESAR's §3.1.E it already covers.
- **Budget:** whether retrieval is bounded, and whether the bound is learned.

## Intersection with ESAR — to be written after reading

The likely intersection is on the **self-critique signal**, which occupies a
position adjacent to ESAR's Evidence Gap Detector (§3.1.C). Whether it is the
same thing depends on whether the critique is about *support of the current
paragraph* or about *what remains missing from the task*. Those are different
questions and the boundary turns on that distinction.

Do not assert the distinction until the text is read.

## Effect on this project

- `contribution_boundary.md` — possible narrowing on the Stopping Policy.
- `configs/examples/` — needs a Self-RAG config with a declared override
  (SPEC §7).
- `docs/research/specification/evaluation_protocol.md` — the non-equivalence
  marking has to be part of the comparison table format.
