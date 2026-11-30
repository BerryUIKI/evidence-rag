# tacer — "Safe Adaptive Context and TACER: Task-Aware Evidence Routing for Token-Efficient Retrieval-Augmented Generation"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: tacer`)
**Access:** open — **full text read 2026-11-30** (GroundLM 2026, pp. 418–433)
**Reviewer confidence:** high. Read the whole paper including appendix rules and limitations.
**Read status:** full (`review_status: reviewed`)

---

## 1. What it does

Studies **context selection as a post-retrieval control problem**: "given the same
candidate list, how much evidence should enter the prompt, and in what form?" (§1).

Two controllers:

- **Safe Adaptive Context** — starts with limited evidence, expands when the
  generated answer appears weak.
- **TACER** — extends it to route between compact evidence and broader context
  using retrieval-side and evidence-coverage signals.

Results: across five datasets, two generators and stronger retrievers, 99.4% of
Fixed Top-10 F1 retained at 60.4% token reduction (TACER); Safe Adaptive Context
99.8% at 55.0%. The authors describe these as **complementary operating points**,
not evidence that TACER universally improves quality.

The paper's own framing of its contribution (§1):

> "TACER is not a new retriever or standalone prompt compressor; it is a
> lightweight **post-retrieval controller** that jointly chooses context
> allocation rather than retrieval coverage."

## 2. Mechanism — the three questions from the brief, answered

### 2.1 Does it issue a new retrieval query? **No.**

This was the most load-bearing unverified claim in the literature set. It is now
verified, from the problem setup (§3.1):

> "For a query q, a retriever returns ranked candidates Rq = [(d1, s1), …,
> (d10, s10)] … **All methods in a retrieval condition share the same candidate
> list; only the context policy changes.**"

And from the limitations (§7):

> "TACER … **cannot recover evidence that retrieval never found.** Its role is
> therefore a context-allocation layer to combine with stronger retrieval…"

There is **one retrieval per query**. The "broader context" that TACER falls back
to is a broader slice *of the same top-10 candidate list* — more of it, in a
different form (full documents, sentence neighbourhoods, a fallback context). It
is not a new query and not a new retrieval.

### 2.2 How is the coverage signal computed, and against what?

Two different "coverage" notions appear, and they are not the same:

| Notion | Definition | Computed against |
|---|---|---|
| **Evidence coverage** (routing signal, Table 1) | "Query length, **lexical overlap, phrase coverage, useful spans across documents**" | The **query**, over the retrieved candidates |
| **Context-query coverage** (fallback rule, Table 13) | A numeric threshold: `< 0.35` triggers +2 risk | The **query**, over assembled context |
| **Answer coverage** (evaluation metric, §A.5) | `|T(a) ∩ T(r)| / |T(r)|` over normalised token sets | The **reference answer** |

The routing signal is **lexical query coverage of the retrieved evidence**. It
answers "do these documents contain the query's terms and spans?" — not "do they
contain the evidence needed to answer?"

The evaluation metric is different again: recall-style overlap between generated
answer and reference answer. **Neither is gold-document coverage.**

### 2.3 What is the expansion rule?

The final policy uses **only query text, retrieval scores, and lexical evidence
coverage** (§3.2) — no dataset identifiers, no extra LLM call before generation.

Table 1 gives four signal families and their routing roles:

| Signal family | Features | Role |
|---|---|---|
| Retrieval concentration | Top scores, score gaps, score mass, entropy | Detect focused vs distributed ranking |
| Evidence coverage | Query length, lexical overlap, phrase, useful spans | Decide whether compact evidence covers the query |
| Answer-form risk | Factoid / multi-hop / long-form cues | Compact vs broader context |
| Fallback risk | Empty answer, weak answer phrase, low answer-context overlap | Expand after an unsupported first pass |

Fallback triggers at total risk ≥ 3 (Table 13), with weighted conditions:
empty answer 10, weak-answer phrase +3, answer-context overlap < 0.08 +3,
context-query coverage < 0.35 +2, and so on.

**The expansion is a second generation pass over a wider slice of the same
candidates**, plus a re-prompt. It costs tokens (the paper counts both the first
attempt and the fallback in its token totals), and it costs no retrieval calls.

## 3. Intersection with ESAR — this is the section that matters

The intersection is **larger than the abstract suggested, and it is now precisely
bounded.**

TACER's decision input includes an evidence-coverage signal. Its output is a
decision about whether to expend more. That occupies the same functional position
as ESAR's Gap Detector (§3.1.C) followed by the Adaptive Retrieval Policy
(§3.1.D).

Three specific overlaps worth stating plainly:

1. **Both use coverage to decide whether to expand.** Confirmed, not inferred.
2. **Both are budget-aware in the token sense.** TACER measures provider-reported
   tokens including both passes; ESAR's H3′ is about coverage and quality under an
   equal budget, which is a superset.
3. **Both treat multi-hop / distributed evidence as the hard case.** TACER routes
   differently for multi-hop shape; ESAR's gap types `missing_relation` and
   `unsupported_subquestion` exist for the same reason.

The paper's central negative finding is also relevant and partly *supports* the
project: "retrieval-score concentration is not a reliable proxy for answer-level
evidence sufficiency: adapting k alone can under-select evidence, especially for
distributed and multi-hop tasks." That is an argument for a richer signal than a
score gap — which is what a structured state claims to be. It is not evidence
*for* ESAR, but it is evidence that the problem ESAR targets is real.

## 4. Difference from ESAR — narrowed to one axis, and it is a clean one

| Dimension | TACER | ESAR |
|---|---|---|
| **Timing** | Post-retrieval | Pre-retrieval |
| **Decision points** | Two at most (first pass, one fallback) | Multiple rounds |
| **What is decided** | How much of the *same* candidate list enters the prompt, in what form | **What to retrieve next** |
| **Can introduce new evidence?** | **No** — explicitly cannot recover what retrieval never found | Yes |
| **Action space** | Re-slice and re-prompt | Query rewrite, scope broadening, independent source, contradiction investigation |
| **Budgeted resource** | Prompt tokens, both passes | Retrieval calls **and** tokens |
| **Signal** | Query-lexical coverage of candidates | Gaps relative to stated evidence requirements |

**The decisive row is "can introduce new evidence."** TACER's own limitations
section states it cannot. That is not a difference of degree; it is a difference
of what the system can do at all. A context controller bounded by the initial
top-10 cannot fix a retrieval miss, and multi-hop questions are exactly where a
retrieval miss is likely — which the paper itself observes ("multi-hop questions
often require more evidence than the retrieval-score curve suggests").

**What this does not establish:** that ESAR's answer to that problem is better.
TACER would say "use a stronger retriever, then apply us." ESAR says "retrieve
more, selected by gaps." Whether the second beats a strong retriever plus TACER is
a different question from whether it beats B9 — and **neither Phase 1 experiment
answers it**, because TACER is not a baseline. That is a limitation of the
baseline set worth recording: ESAR's practical competitor is a strong retriever
plus a good context controller, and the project's B9 control isolates *structure*
but not *this*.

## 5. What is reusable

| Component | Worth borrowing? | Cost |
|---|---|---|
| **The fallback-risk rule table** (Table 13) | Yes — a concrete, cheap, published rule set for "the answer looks unsupported" | Free; it is published and interpretable |
| **Answer coverage as a secondary metric** | Yes — `|T(a) ∩ T(r)| / |T(r)|` is a recall-style lexical metric complementary to F1 | Trivial to implement |
| **Token accounting including fallback passes** | Yes — ESAR's `budget.input_tokens` should include every generation, as TACER does in real use | Requires the loop to sum across attempts, which ADR-006 already specifies |
| **The "cannot recover what retrieval never found" framing** | Yes, as a piece of the contribution argument | Free |

**Not reusable:** the routing policy itself. It operates on a fixed candidate list
with lexical coverage; ESAR's decision is over a different action space.

## 6. What is not answered

- Whether TACER's routing helps at all with a corpus of 100K documents rather than
  a 200-example-per-dataset setting with TF-IDF retrieval over a small pool.
- Whether a *query-coverage* signal degrades differently from a *gold* signal on
  BrowseComp-Plus-style adversarial queries.
- Whether the fallback's second pass is a fair comparison point for a
  retrieval-issuing method at equal token cost.

## 7. Unverified

Nothing load-bearing remains. The three questions in the brief are answered from
the text, not inferred.

One thing read but not independently checked: the reported F1 retention figures.
They come from the paper's own harness and have not been reproduced here.

## 8. Effect on this project

**Contribution boundary: narrowed, and now defensible.**

- `contribution_boundary.md` §2.1 needs rewriting. The previous version said "the
  defensible distinction is one of timing and action space, not of signal." That is
  now too soft. The load-bearing distinction is **the ability to introduce new
  evidence**, which TACER states it does not have. Timing and action space follow
  from it.
- The "five dimensions, no dimension on signal" framing survives, but the ordering
  changes: **evidence-introduction is first**, because it is the one a reader can
  check against TACER's own limitations section.
- **A new limitation to record:** ESAR's practical competitor is "strong retriever
  + TACER", which is not in the baseline set. B9 controls for structure; nothing
  controls for "a context controller on top of the same retriever". This is worth
  a `DECISIONS.md` entry at Week 3 when the baseline set is finalised — either add
  a B3+TACER-style condition or state why not.

**`research_gap_matrix.md`:** TACER's row can now be filled. See the updated
matrix.

**`paper_registry.yaml`:** `review_status: reviewed`.
