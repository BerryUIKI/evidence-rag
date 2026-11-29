# Literature review v1

**Status:** skeleton. This document reads the completed
`research_gap_matrix.md` into prose. The matrix is currently almost entirely
`unread`, so this review states what the project's position is and what would
change it — not what the papers say.

**Rule carried from SPEC §6.1 and Gate 1:** no comparative statement about
SC-RAG appears anywhere in this document, beyond noting that it exists and that
its mechanism is unknown. There is a check for this at the bottom.

## 1. Why the problem is worth studying

The motivation does not depend on any of the papers being read, which is why it
can be written first.

Conventional RAG retrieves from a fixed query. Iterative and agentic systems add
rounds, decomposition and tool selection — but more retrieval is not the same as
better evidence. SPEC §2.2 names six failure modes that follow from this:
duplicate retrieval, unrecognised gaps, premature conclusions, unnecessary
retrieval after sufficiency, poor budget allocation, and weak contradiction
tracking.

AgenticRAGTracer's reported finding gives the two most important of these an
independent, quantitative form: the strongest model reaches 22.6% exact match on
the hardest subset, with failures concentrated in chains that stop too early or
extend too far (`notes/agenticragtracer.md` §1). That is precisely what a gap
detector and a stopping policy are for.

So the premise — that step allocation is a real and unsolved failure mode — is
supported. What is not yet established is that any of ESAR's specific
mechanisms improve it.

## 2. What the baselines establish, and what they cannot

The baseline ladder in SPEC §7 is not a list of competitors. It is a sequence of
decreasing triviality in the explanations for any observed gain:

| Baseline | What beating it would prove | What it would not |
|---|---|---|
| B7 fixed-round | Adaptivity beats rigid iteration | Anything about structure |
| B5 IRCoT | Interleaved reasoning-driven retrieval is beaten by *something* | Whether the something is the state |
| B9 strong agent | **Structure helps** — the only clean test | — |
| B10 dedup agent | The gain is a mechanism, not bookkeeping | — |

The review's main job on baselines is to check that B5 and B6 are reproduced
faithfully enough that the ladder holds. B6 in particular is known to be
compromised (SPEC §7: a specially trained model, not a prompt-only method), and
`notes/self_rag.md` records why that matters for the comparison table.

## 3. Where the boundary is now

Two parts of the boundary are settled enough to state, and both are narrow.

**Against TACER.** The distinction is timing and action space, not signal. Both
use evidence coverage; TACER decides *how much of what was retrieved enters the
prompt*, ESAR decides *what to retrieve next*. Five dimensions of difference are
tabulated in `notes/tacer.md` §4, and every one of them is timing or action
space. There is no dimension on which the two differ in what they measure.

**Against the "structured representation" label.** SPEC §6.1 permits structured
Evidence State as a *design choice* and not as a contribution, and GraphRAG is
the concrete reason: graph-structured retrieval representation already exists.
The claim that remains available is not "we use a structure" but "a structure
over the *search*, rather than over the *corpus*, changes retrieval decisions in
a way that survives comparison with B9."

**Against SC-RAG.** No statement is made. Its mechanism is unknown
(DECISIONS D-001) and the project makes no priority claim over it. Any future
draft asserting freshness relative to this work is a Gate 1 failure.

## 4. What is still open

Everything in the matrix marked `unread`. Specifically, in reading priority:

1. **TACER** — does it ever issue a new query? One question, and it decides
   whether the boundary is five dimensions or one.
2. **IRCoT** — how is the next query produced, and is its stopping rule fixed
   or signal-driven? B5 is the baseline ESAR most plausibly beats, and the
   review must say why that is not the interesting comparison.
3. **Self-RAG** — is the critique about support for the current output, or about
   what the task still lacks? Only the second would narrow the Stopping Policy.
4. **GraphRAG** — corpus-level versus task-level structure.
5. **RAPTOR** — offline hierarchy versus in-session state.

## 5. What would force a rewrite

Stated in advance so it is not negotiated after the fact:

- TACER issues new queries → the timing axis collapses.
- Any readable method shows gap detection plus retrieval planning → the
  contribution narrows to the combination plus budget-aware stopping.
- Self-RAG's critique operates on task-level gaps → the Stopping Policy loses
  its distinctiveness.

None of these stops the experiment. Each changes what can be claimed, and the
claim is written last for exactly this reason.

## Gate 1 self-check

| Requirement (SPEC §12) | Status |
|---|---|
| TACER distinction stated as timing and action space | ✅ `notes/tacer.md` §4, this §3 |
| Contribution statement names which item is a finding | ✅ `publication/contribution_boundary.md` |
| SC-RAG cited at title level, unknown cells marked, no priority claim | ✅ this section |
| No claim of being first, or novel relative to SC-RAG | ⏳ checked mechanically, see below |

The mechanical check — `grep -riE '\bfirst\b|novel relative' docs/` — must
return no hit outside this sentence. It is re-run in the verification step of
every documentation change.
