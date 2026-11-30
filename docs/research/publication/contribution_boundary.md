# Contribution boundary

**This document decides what the paper will be allowed to claim.** It is written
before the experiment for one reason: a contribution statement written afterwards
is a description of what happened, not a claim that can be tested.

**Gate 1 is evaluated against this document.**

---

## 1. The five candidate contributions, sorted by what kind of thing they are

SPEC §6.1 lists five. They are not equivalent, and the difference matters:

| # | Candidate | Kind | Can a reviewer grant it without evidence? |
|---|---|---|---|
| 1 | Explicit structured Evidence State | Design choice | **Yes** — it is visible in the schema |
| 2 | Measurable Evidence Gap Detection | Design choice | **Yes** — it is visible in the enum |
| 3 | Gap-driven retrieval action selection | Design choice | **Yes** — it is visible in the action list |
| 4 | Budget-aware retrieval and stopping policy | Design choice | **Yes** |
| 5 | **Experimentally demonstrated incremental value over strong agentic baselines** | **Finding** | **No — this is the contribution** |

A reviewer will grant 1–4 and still reject the paper, because all four describe
what ESAR *is*. Only 5 describes something the project will have *shown*.

**Consequence for every document in this repository:** no phrasing may present
items 1–4 as contributions. They are the method. The contribution is whether the
method helps, measured against B9 and B10.

---

## 2. Where the boundary sits, against each neighbour

### 2.1 TACER — the ability to introduce evidence

**TACER has been read in full** (2026-11-30; `notes/tacer.md`). The boundary
below is stated from its text, not its abstract.

**What is the same.** Both use an evidence-coverage signal to decide whether to
expend more. TACER's decision input includes lexical query coverage of the
retrieved candidates; so does ESAR's. Any claim that ESAR is novel for *using
coverage to decide whether to expand* is false and will be rejected on sight
(SPEC §6.1).

**What differs — the load-bearing statement:**

> **TACER cannot introduce evidence that retrieval did not return. ESAR can.**

This is not an inference about internals. It is TACER's own scope statement:

> "TACER … cannot recover evidence that retrieval never found. Its role is
> therefore a context-allocation layer to combine with stronger retrieval."
> — TACER §7 (Limitations)

and its own problem setup:

> "All methods in a retrieval condition share the same candidate list; only the
> context policy changes." — TACER §3.1

One retrieval per query; the controller re-slices what came back. A context
controller bounded by the initial top-10 cannot fix a retrieval miss.

**Everything else follows from that:**

| Dimension | TACER | ESAR |
|---|---|---|
| Timing | Post-retrieval | Pre-retrieval |
| Decision points | Two at most (first pass, one fallback) | Multiple rounds |
| What is decided | How much of the same candidates enters the prompt, in what form | What to retrieve next |
| **New evidence possible?** | **No** | **Yes** |
| Action space | Re-slice and re-prompt | Rewrite, broaden, independent source, contradiction investigation |
| Budgeted resource | Prompt tokens, both passes | Retrieval calls and tokens |

**Why this ordering matters.** The earlier draft led with timing and action space
and treated "cannot introduce evidence" as implied. That buried the strongest
claim under two weaker ones. A reader can check the evidence-introduction
statement against TACER's limitations section in one paragraph; the timing claim
requires reading §3.1. Lead with the checkable one.

**Why it is also partly supported by TACER's own findings.** The paper's central
negative result is that "retrieval-score concentration is not a reliable proxy for
answer-level evidence sufficiency" and that adapting k alone under-selects
evidence "especially for distributed and multi-hop tasks". That is independent
evidence that the problem ESAR targets — evidence the retriever never surfaced —
is real. It is not evidence that ESAR solves it.

**Still not claimed here:** that ESAR beats TACER. TACER's answer to a retrieval
miss is "use a stronger retriever, then apply us." ESAR's is "retrieve more,
selected by gaps." Which works better is untested and **not tested by Phase 1**,
because TACER is not a baseline.

**That gap is the most important limitation in this document.** ESAR's practical
competitor is a strong retriever plus a good context controller, and the baseline
set controls for structure (B9) but not for that. Recorded in `DECISIONS.md` at
Week 3 when the baseline set is finalised: either add a B3+TACER-style condition
or state why not.

### 2.2 SC-RAG — no claim at all

**Status:** full text unobtainable. Closed access, no abstract in any index, no
open copy. See `notes/sc_rag.md` and DECISIONS D-001.

**What is permitted:**

- Citing it by title, authors, venue and DOI.
- Listing it in the comparison matrix with every cell marked `unknown`.
- Noting that its named mechanism is self-corrective chain-of-thought, labelled
  as inferred from the title.

**What is prohibited**, and this list is the operative content of this section:

| Prohibited phrasing | Why |
|---|---|
| "the first to…" | Asserts priority over an unread paper |
| "novel relative to SC-RAG" | Same |
| "unlike SC-RAG, ESAR…" | Requires knowing what SC-RAG does |
| "SC-RAG addresses X but not Y" | Same |
| Any summary of its mechanism beyond the title | Invention |

**The residual risk, stated plainly:** if SC-RAG already implements a structured
evidence state with gap-driven retrieval, the novelty framing must be rewritten
after the fact. That cost is an edit to an introduction, not a redesign — which
is why the project proceeds rather than blocking (D-001).

### 2.3 IRCoT — the reasoning chain is not a state, and the stop is not about evidence

**IRCoT has been read in full** (2026-11-30; `notes/ircot.md`).

Three axes are shared with ESAR: multi-round retrieval, a query derived from the
current reasoning, and evidence accumulating across steps. IRCoT proved that
pattern works — up to 21 retrieval points and 15 QA points over one-step retrieval
on HotpotQA, 2WikiMultihopQA, MuSiQue and IIRC.

**Three axes differ, and each is a place ESAR claims something:**

| Axis | IRCoT | ESAR |
|---|---|---|
| State | CoT text chain + unordered bag of ≤15 paragraphs | Machine-readable structure |
| Action selection | **Fixed rule**: the next query *is* the last CoT sentence | Policy over five actions |
| Stopping | String match `"answer is"`, or 8 steps | Evidence sufficiency and budget |

**Why B5 is not the decisive comparison.** IRCoT's adaptivity is *content-driven
but rule-fixed*: what the model says varies, but the mapping from state to action
never does, because there is only one action. ESAR's claim is about the mapping,
and a baseline with no mapping cannot test it.

That is not a weakness of IRCoT — it is a scope statement. IRCoT asked whether
interleaving works; it did not ask whether the decision rule matters. Which is why
their own limitations section says:

> "Future work can focus on, for instance, **dynamically deciding when to retrieve
> more information and when to perform additional reasoning with the current
> information**."

**This is the strongest available citation** that the problem is recognised as
unsolved by the authors of the closest iterative baseline. It supports the
problem, not the solution, and the distinction must survive into any draft.

**The sharpest specific gap — stopping.** IRCoT terminates when the generated CoT
contains `"answer is"`. That is a **fluency signal**: the model stops because it
wrote the phrase, not because the evidence supports a conclusion. A model that
hallucinates an early answer stops early; one that hedges runs to the 8-step cap.
ESAR's Stopping Policy (§3.1.E) exists for exactly this, and this is a better
statement of the motivation than the abstract's.

**A methodological debt to IRCoT, not a difference.** IRCoT explicitly rejects
Recall@k / Precision@k when the retrieved set size varies by condition, and
instead caps every system at 15 paragraphs and measures gold recall within what
was retrieved (§4, footnote 7). **That is the budget-normalized coverage endpoint
this project proposes**, published in 2023 with the reasoning spelled out. It
should be cited as a precedent, not presented as a design choice.

**Consequence for the baseline ladder:** IRCoT (B5) is the baseline ESAR most
plausibly beats, and beating it is the least informative result in the ladder. B5
establishes that the iterative floor is set high enough that beating B7 is
uninteresting. It does not establish anything about structure.

### 2.4 Self-RAG — a different question, not a weaker answer

**Self-RAG has been read in full** (2026-11-30; `notes/self_rag.md`).

Self-RAG is the closest thing in the literature to the premise that the retrieval
decision should live inside generation rather than in a fixed pipeline. It is a
genuine relative, and the comparison must be precise about *why* it is not
like-for-like.

| | Self-RAG | ESAR |
|---|---|---|
| Decides **whether** to retrieve | **Yes** | Yes |
| Decides **what** to retrieve next | No | **Yes** |
| Accumulates state across steps | **No** | Yes |
| Stops on an evidence signal | `n/a` — no retrieval rounds to terminate | Yes |

**Self-RAG answers "whether"; ESAR answers "what".** Those are different
questions, and a table that treats them as competing methods would be misleading.

The overlap is real and worth stating: both move the retrieval decision inside the
generation loop. Self-RAG does it by learning a reflection token whose probability
triggers retrieval; ESAR by reading a structured state. Same question, different
instrumentation, different granularity of answer.

**B6 is dropped from Phase 1, and the reason is stronger than inconvenience.**
Self-RAG requires (a) fine-tuning a 7B model on 4×A100 and (b) reflection-token
probabilities, which its own Appendix A.2 states are unavailable from black-box
APIs. Neither is available here. A prompted approximation would not be Self-RAG —
it would be a different mechanism wearing the ID, which is exactly the attribution
error SPEC §14.4 forbids.

`notes/self_rag.md` §5 sets out all four options. Dropping B6 costs the ladder a
reference point and nothing else: the decisive comparison is B9/B10, and B5
already covers iterative retrieval.

**One caveat carried forward:** the paper never ablates the fine-tuning against
the reflection tokens, so it is unknown how much of Self-RAG's gain is the tokens.
That is a reason to be careful citing its numbers, not a reason to run it.

### 2.5 GraphRAG — "structured representation" is not the contribution

**GraphRAG has been read in full** (2026-11-30; `notes/graphrag.md`).

GraphRAG builds a corpus-level entity/relation/claim graph **offline**, partitions
it with hierarchical Leiden community detection, pre-generates a summary per
community, and answers a query by map-reducing those summaries (§3.1). Nothing is
conditioned on the query until the map-reduce step, and nothing accumulates during
a task.

**The structures are different objects:**

| | GraphRAG | ESAR |
|---|---|---|
| Represents | Corpus content: entities, relations, claims | Search state: subquestions, gaps, contradictions, budget |
| Built | Offline, before any query | During the task, per query |
| Conditioned on the question | No | Yes |
| Changes during the task | No | Yes |

**And they target different tasks, by GraphRAG's own design.** Its
question-generation algorithm requires questions that "require understanding of
the entire corpus" and that "**do not require retrieval of specific low-level
facts**" (§3.2, Algorithm 1). GraphRAG is built for global sensemaking; it is
explicitly not built for the fact-seeking questions BrowseComp-Plus and MuSiQue
contain.

**Why this section exists.** SPEC §6.1 permits "explicit structured Evidence
State" as a design choice but forbids claiming it as a contribution, and GraphRAG
was the concrete reason: "we use a structure" is not a novelty claim when graph
structure over a corpus already exists. That reason now has a citation and a
precise form — the overlap was lexical, not mechanistic. The §6 related-work
table's phrase "structured evidence representation" for GraphRAG's relevance
column was a false overlap.

**The one genuine adjacency:** GraphRAG's entity/relation/**claim** extraction
produces something that could support a claim-level evidence record. It does not
use it that way — extracted claims become community summaries, not an evidence
ledger — but the extraction step is closer to ESAR's `supported_claims` than
anything else in the matrix.

---

## 3. The contribution statement

### The draft

> ESAR maintains a structured, machine-readable representation of the evidence a
> research task has acquired and the gaps it has left, and selects each retrieval
> action from that representation rather than from an unstructured working
> memory. In a controlled comparison against a strong LLM agent given the same
> model, tools and retrieval budget, and against that agent augmented with a
> trivial deduplication rule, [RESULT].

### Why it is written this way

- It names the **comparison**, not the method, as the claim. The method is
  visible in the schema; the claim is that it helps.
- It includes B10, not only B9. A statement naming only B9 would be technically
  honest and strategically incomplete: if B10 captures the gain, the sentence is
  false even though B9 was beaten.
- `[RESULT]` is left unfilled. Writing the result first is how a contribution
  statement becomes a hypothesis with the answer attached.

### The sentences that would falsify it

Recorded in advance so the rewrite is mechanical rather than negotiated:

| Observation | What the statement must become |
|---|---|
| B11 ≈ B9, B11 > B10 | The contribution is not the structured state; it is the fact that deduplicating helps. The statement must drop "structured" and claim the dedup finding — which is a smaller contribution and must be presented as such |
| B11 > B10 ≈ B9 | The gain is deduplication, which B10 already implements more cheaply. The statement cannot claim structure |
| B11 > B9, B11 ≈ B10 | **The most damaging outcome and the most likely one.** Deduplication captures most of the gain; the state adds little. The honest statement is that gap-driven selection and deduplication are hard to separate, and the paper becomes a negative result about state complexity |
| Coverage up, correctness flat (2×2 top-right unchanged) | A retrieval effect without a reasoning effect. The claim narrows to coverage; the "improves multi-document reasoning" clause must be removed |
| Correctness up, coverage flat (2×2 bottom-left up) | The failure signature of SPEC §9.6: guessing, not retrieval. No contribution to claim |

**The third row is why B10 exists.** Without it, the third row would be
indistinguishable from the first, and the paper would claim a contribution it does
not have.

---

## 4. What this document forbids in any future draft

| Prohibited | Source |
|---|---|
| Claiming evidence tracking, adaptive retrieval, or iterative retrieval as novel | SPEC §6.1 |
| Presenting items 1–4 of §6.1 as contributions | SPEC §6.1 |
| Any priority claim over SC-RAG | DECISIONS D-001 |
| Claiming structure as the mechanism without the B10 comparison | SPEC §7 |
| Reporting cross-environment generalization | H4 is not tested in Phase 1 |
| Describing a B7-only comparison as a result | SPEC §7.1.3 |
| Presenting Self-RAG as a controlled comparison | SPEC §7 |

## 5. Maintenance

This file changes when:

- A near-neighbour is read and its row in `research_gap_matrix.md` changes.
- A hypothesis is falsified, per §3's table.
- SC-RAG's full text becomes available (D-001's reversal condition).

Every change is recorded in `DECISIONS.md`. A boundary that moves without a
record is a boundary that was never a boundary.
