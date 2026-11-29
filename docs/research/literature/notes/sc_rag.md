# sc_rag — "Towards evidence-aware retrieval-augmented generation via self-corrective chain-of-thought"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: sc_rag`)
**Access:** closed
**Read:** nothing. Bibliographic record only, verified 2026-11-30.

## What is known

| Field | Value | Source |
|---|---|---|
| Title | Towards evidence-aware retrieval-augmented generation via self-corrective chain-of-thought | DOI record |
| Authors | Youlan Li, Wenjun Ke, Jiajun Liu, Peng Wang, Jianghan Liu, Yao He | DOI record / OpenAlex |
| Venue | Information Processing & Management | DOI record |
| Year | 2025 | DOI record |
| DOI | 10.1016/j.ipm.2025.104369 | DOI record |

## What is not known

Everything about the mechanism. Not "we could not find it in the time
available" — it is not reachable. Three retrieval routes were tried and all
failed; the table of attempts is in `paper_registry.yaml` under
"Verification routes retried".

Specifically unknown, and these are the questions that would decide how much
the contribution boundary has to move:

- Does it maintain a structured, machine-readable state, or a reasoning trace?
- Does it detect gaps, and on what signal?
- Is its stopping criterion adaptive or fixed?
- Does it separate retrieved evidence from generated claims?

None of these may be answered by inference.

## The one thing the title licenses

The named mechanism is **self-corrective chain-of-thought**: a reasoning-trace
construct. ESAR's claim rests on a **state**-level construct that is updated
and queried independently of the reasoning text.

That is a difference in kind, and it is the strongest statement this note
supports. It rests on a title and must be labelled as inferred wherever it
appears — including in `contribution_boundary.md`.

## Effect on this project

None on the experiment; one constraint on the writing.

- **No priority claim** over this work, explicit or implied, in any document,
  report, abstract, or submission. See DECISIONS D-001 and SPEC §6.1.
- Its row in `research_gap_matrix.md` is `unknown` in every cell.
- It is cited at title level and not characterised mechanism-by-mechanism.

## If access is obtained

D-001's reversal condition applies. On reading, this note is rewritten with the
full template, §6.1 of the spec and `contribution_boundary.md` are revised, and
the revision is recorded in `DECISIONS.md`. The expected cost is an edit to an
introduction, not a redesign — which is why the project proceeds without it.
