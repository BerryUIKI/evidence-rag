# tacer — "Safe Adaptive Context and TACER: Task-Aware Evidence Routing for Token-Efficient Retrieval-Augmented Generation"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: tacer`)
**Access:** open (ACL Anthology)
**Read:** abstract only, 2026-11-30
**Reviewer confidence:** medium on mechanism, low on internal detail — nothing below §3 has been read from the body.

> **Priority note.** This is the highest-priority near-neighbour in the
> registry. SPEC §6.1 requires the distinction from ESAR to be stated in terms
> of timing and action space. The sections below that rest on the abstract are
> marked `[abstract]`; everything else is open and must be read from the body
> before `contribution_boundary.md` is finalised.

## 1. What it does `[abstract]`

Frames context selection as a **post-retrieval control problem**: deciding how
much evidence enters the prompt and in what form. Safe Adaptive Context starts
with little evidence and expands when the answer appears weak. TACER extends it
by using retrieval-side and evidence-coverage signals to choose between compact
evidence and broader context.

Reported results `[abstract]`: across five datasets, two generators and
stronger retrievers, 99.4% of Fixed Top-10 F1 retained at 60.4% token reduction
(TACER); 99.8% at 55.0% (Safe Adaptive Context). The paper's own framing of its
contribution is "practical quality-preserving efficiency through task-aware
context control" — **not** universal quality improvement.

## 2. Mechanism

- **Evidence representation** `[abstract]`: an evidence-coverage signal over the
  already-retrieved set. Whether anything more structured is maintained is
  **not established from the abstract** — read the body.
- **Retrieval decisions** `[abstract]`: this is the key point. The decision is
  *how much context to include*, not *what to retrieve next*. The abstract
  describes routing between compact and broad context, not issuing new queries.
- **Stopping** `[abstract]`: not about terminating retrieval; about bounding
  how much retrieved material is presented.
- **Budget** `[abstract]`: prompt tokens are the budgeted resource.

## 3. Intersection with ESAR

This is where the boundary is decided, so it comes before the differences.

TACER's decision input **includes evidence coverage**. Its output is a decision
about whether to expand. That occupies the same functional position as ESAR's
Evidence Gap Detector (SPEC §3.1.C) followed by the Adaptive Retrieval Policy
(§3.1.D).

**Therefore: any claim that ESAR is novel for "using evidence coverage to
decide whether to expand" is false.** SPEC §6.1 states this outright. It will
be rejected on sight.

The second overlap is the objective. TACER's stated contribution is
quality-preserving efficiency, and ESAR's H3′ is about coverage and answer
quality under an equal budget — which includes efficiency. If ESAR ends up
claiming "same quality at lower cost", it is claiming TACER's result.

## 4. Difference from ESAR

Each difference is named on the dimension it lives on, per SPEC §6.1.

| Dimension | TACER | ESAR |
|---|---|---|
| **Timing** | Post-retrieval, within an already-retrieved set | Pre-retrieval, from the evidence state |
| **Decision points** | One per query | Multiple rounds |
| **What is decided** | How much enters the prompt | What to retrieve next |
| **Action space** | Expand / contract context | Query rewrite, scope broadening, independent-source search, contradiction investigation, stop |
| **Budgeted resource** | Prompt tokens | Retrieval calls and tokens |

Note that every row is timing or action space. **No row is a row about signal**,
because on signal the two are the same. That is the honest state of the
boundary.

Whether this distinction produces measurable improvement is exactly what B9
(SPEC §7.1.1) is designed to test. It must not be asserted in an introduction,
an abstract, or a contribution statement before that test is run.

## 5. What is reusable

To be filled after reading the body. Candidates worth checking:

- The evidence-coverage signal definition — if ESAR's coverage metric differs
  from theirs without a stated reason, that needs justifying.
- Their evaluation protocol for token-efficiency claims, since H3′ will have to
  make a comparable claim.

## 6. What is not answered

- Does TACER ever issue a new retrieval query, or only re-select from what was
  retrieved? This single question changes the size of the boundary materially.
- How is the evidence-coverage signal computed, and against what reference —
  the query's requirements, or a proxy?
- Is the expansion decision one-shot or iterative within the retrieved set?

## 7. Unverified

- That TACER performs no additional retrieval. The abstract implies it, but
  "post-retrieval control" could still include one re-retrieval in a two-stage
  design. **This is the most load-bearing unverified claim in the file.**

## 8. Effect on this project

- `contribution_boundary.md` — the timing/action-space framing comes from here.
- `docs/research/specification/evaluation_protocol.md` — the efficiency metric
  definitions must be comparable to TACER's or explicitly distinguished.
- If §7's unverified claim turns out false, the boundary narrows further and
  `DECISIONS.md` gets an entry.
