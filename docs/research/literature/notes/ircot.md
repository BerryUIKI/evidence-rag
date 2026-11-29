# ircot — "Interleaving Retrieval with Chain-of-Thought Reasoning for Knowledge-Intensive Multi-Step Questions"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: ircot`)
**Access:** open (ACL Anthology)
**Read:** not yet — `review_status: unread`
**Reviewer confidence:** none. Nothing below is from the paper.

> **This note is a skeleton.** It contains no mechanism claims. Fill it from
> the text before citing it.

## Role in this project, as fixed by SPEC

| Where | What SPEC says |
|---|---|
| §6 table | "Interleaving retrieval and reasoning" — relevance: "Iterative retrieval baseline" |
| §7 | Baseline **B5**, described as "IRCoT or an equivalent" |

The escape hatch matters. If IRCoT proves hard to reproduce faithfully under the
project's tooling, SPEC permits an equivalent iterative baseline instead — but
an "equivalent" that is quietly weaker than IRCoT would make B5 a straw man,
and B5 is already only a mid-tier control. Whatever is substituted must be
documented as a substitution, with the reason.

## Why this baseline matters more than its position in the table

B5 and B7 sit on either side of the line the paper's argument depends on:

- **B5** is interleaved retrieval with no explicit state, terminated by
  whatever rule IRCoT uses.
- **B7** is fixed-round retrieval, deliberately weak.
- **B9** is a full agent with a scratchpad and no structured state.

If ESAR beats B5 and B7 but not B9, the claim is about structure. If it beats
B9 too, the claim is stronger. B5's role is to establish that the baseline
floor for "iterative but unstructured" is set high enough that beating B7
alone is uninteresting. SPEC §7 makes this explicit: winning against B7 proves
adaptivity is better than no adaptivity, nothing more.

## What to establish when reading

- **Evidence representation:** what is carried between rounds — the paragraph
  text, the reasoning chain, or both. Note carefully: the reasoning chain is
  not a structured state, and the review should say so rather than treating any
  cross-round memory as a state.
- **Retrieval decisions:** how the next query is produced from the current
  reasoning step. This is the mechanism ESAR's action selection is most
  directly compared against.
- **Stopping:** IRCoT's termination rule. If it is fixed-round or answer-triggered,
  that is the gap ESAR's §3.1.E aims at.
- **Budget:** bounded or not.

## Intersection with ESAR — to be written after reading

The likely intersection is on **multi-round retrieval driven by the current
reasoning state**. That is close to ESAR's §3.1.D, and the distinction will
probably be that IRCoT's state is a text chain rather than a queryable
structure — which is precisely the distinction B9 is designed to test
directly.

That is a reason to expect ESAR to beat B5. It is not a reason to expect it to
beat B9, and the report must not conflate the two.

## Effect on this project

- `contribution_boundary.md` — the iterative-retrieval floor.
- `docs/architecture/decision_register.md` A-05 (agent loop abstraction) — B5 is
  the second consumer of the loop after B7, and its shape constrains how
  general that abstraction must be.
