# Open questions

Questions the specification does not answer and which the architecture cannot
proceed without. Each states the question, why it matters, what the default is
if nobody decides, and where the answer would be recorded.

A-entries in `decision_register.md` are decisions with a shape. Q-entries are
gaps: there is no option list because the answer is not yet known to anyone.

---

## Q-01 — Self-assessed coverage versus gold-relative coverage

**The question.** The agent's `source_coverage` field and the evaluation's
`gold_relative_coverage` metric share a name and nothing else. Are they two
fields with two names, or one field used for both?

**Why it matters.** The agent cannot see gold. Its coverage is a belief; the
metric is a fact. If an implementation uses one name, the retrieval policy will
optimise the belief while the report measures the fact — and **the mismatch will
read as a method that fails to deliver rather than a measurement error.** This is
the most likely way for this project to produce a confidently wrong conclusion.

**Default if undecided.** Someone writes `coverage` for both, and it takes weeks
to notice.

**Where the answer lives.** `docs/research/specification/terminology.md`
prescribes the naming (`self_assessed_coverage` / `gold_relative_coverage`);
`evidence_state_semantics.md` queues the rename from `source_coverage` to
`self_assessed_coverage` for v1. **What is not yet decided is whether the rename
happens before implementation or after** — and it must happen before any code
reads the field.

---

## Q-02 — Where does deduplication happen for non-B10 conditions?

**The question.** When a retriever returns a docid already seen, do B1–B9
deduplicate it at the agent or context layer?

**Why it matters.** This is the question that determines whether B10 is a
meaningful control at all. If every condition already deduplicates before
assembling context, then B9 contains B10's behaviour and B10 measures nothing new
— and the entire "is the contribution just dedup" test collapses.

**The two positions:**

- **Dedup at context assembly, for all conditions.** Sensible engineering — you do
  not put the same paragraph in a prompt twice. But then B10's "difference" is
  only in the *query* (not re-issuing), not in the context.
- **Dedup only in B10.** Then B10's advantage includes not wasting calls, which
  is the intended comparison, but B1–B9 are producing context with duplicates in
  it, which is an artificial handicap.

**Neither is obviously right, and the specification does not say.**

**Default if undecided.** Each condition does whatever its author thought of,
and the B10 comparison is uninterpretable.

**Where the answer lives.** `decision_register.md` A-05 (the loop decides what
goes into context), and once decided it must be stated in
`configs/examples/b9_strong_agent.json`'s notes and in `evaluation_protocol.md`'s
duplicate-retrieval metric definition.

**Interaction with the metric.** `duplicate_rate` in
`evaluation_protocol.md` §2.4 measures repeats in *retrieved* docids, which is
unaffected by context dedup. That is the right choice — it keeps the metric
measuring retrieval waste — but it means the metric alone will not reveal a
context-level dedup difference between conditions.

---

## Q-03 — Does B0 appear in any BrowseComp-Plus comparison?

**The question.** SPEC §7.2 declares B0 undefined as a no-retrieval control on
BrowseComp-Plus, and permits a *retrieved-subset* control under a different
label. Does the pilot include one?

**Why it matters.** A long-context comparison is one of the most obvious questions
a reviewer will ask ("is retrieval even necessary?"). If it appears, it must be
labelled correctly and reported separately; if it does not, the report should say
why rather than leaving a gap.

**Default if undecided.** B0 is run on BCP as if it were a no-retrieval baseline,
which compares a model against 100,000 documents it cannot see, and produces a
near-zero result that means nothing.

**Where the answer lives.** `evaluation_protocol.md` §4.1 (what is compared).

---

## Q-04 — What happens to evidence that was retrieved but truncated out?

**The question.** `schemas/per_query_result.json` has a single
`retrieval.evidence_text_used` boolean. The evidence state has a per-item
`used_in_context`. When context is truncated and 3 of 8 retrieved documents are
dropped, what does the record say?

**Why it matters.** Three behaviours are possible and they are not equivalent:

- `evidence_text_used: true` if *any* text was used — true even when most of the
  evidence never reached the model.
- `false` unless *all* were used — hides the common case.
- Truncation is invisible in the record entirely.

The second failure is the dangerous one: a condition could retrieve the perfect
document and fail to show it to the model, and the record would look like a
retrieval success with a reasoning failure — the top-right cell of the 2×2, which
is the cell ESAR is supposed to move. A truncation artefact would be
indistinguishable from the method working.

**Default if undecided.** The flag is set whenever anything was used, and
truncation silently inflates the top-right cell.

**Where the answer lives.** Likely a schema change — either per-item in the
record, or a `truncated_docids` field. A schema change requires a
`schema_version` bump and a DECISIONS entry per `schemas/README.md`.

---

## Q-05 — Is reranking a retrieval call?

**The question.** B3 reranks. B1 and B2 do not. If reranking counts as a retrieval
call, B3 has a higher effective cost; if it does not, B3 gets an advantage for
free.

**Why it matters.** SPEC §7.1 requires equivalent budgets. If reranking is free,
a condition that reranks twice costs the same as one that reranks once, and the
budget no longer means what it says.

**Current position** in `task_specification.md` §"Budget semantics": reranking is
**not** a retrieval call, because it operates on already-retrieved documents.
That is written down and is a defensible default — but it is a project decision,
not a specification requirement, and it should be confirmed rather than inherited.

**Second half of the question.** Does reranking consume input tokens? If the
reranker is an LLM, yes, and the token budget already accounts for it. If it is a
cross-encoder, no, and the comparison is between conditions with different hidden
costs.

**Where the answer lives.** `task_specification.md` and `configs/schema.json`
`budget` (possibly a separate `max_rerank_calls`, or a note that reranking is
uncounted by design).

---

## Q-06 — How is the B9 scratchpad size-matched to the evidence state?

**The question.** H1′ compares an agent with a structured state against one with
a scratchpad of "equivalent size". Nothing defines the equivalence, and nothing
enforces it.

**Why it matters.** If B9's scratchpad is unbounded, H1′ becomes a test of
context-window size rather than of structure — a confound squarely inside
SPEC §14.4's list. If it is too small, B9 is a weak baseline and a win against it
is uninformative for the opposite reason.

**Candidate measures of "equivalent":**

| Measure | Problem |
|---|---|
| Same token count | A scratchpad naturally compresses; matching tokens gives B9 more information |
| Same number of facts recorded | Requires B9 to have a notion of a fact, which is what it does not have |
| Same character budget for the working memory | Cheap and arbitrary |
| Budget as a fraction of the context window | Comparable across models, not across representations |

**None of these is obviously correct**, which is why this is a question rather
than a decision.

**Default if undecided.** B9's prompt grows with the number of rounds and the
comparison silently becomes "more memory wins".

**Where the answer lives.** `configs/schema.json` (a `tools` or `extensions`
field for memory size), `evaluation_protocol.md` (an explicit note on what H1′
does and does not control), and `hypotheses.md` H1′'s known-confound note.

---

## Q-07 — What is the non-inferiority margin for H2′?

**The question.** H2′ requires ESAR to be "at least as high as B9" on the
endpoint. That is a non-inferiority claim, and a non-inferiority test needs a
declared margin. None is set.

**Why it matters.** Without a margin, "at least as high" is either a two-sided
test with an arbitrary threshold or a description written after seeing the
number. Both convert a hypothesis into a rationalisation.

**The tension.** A small margin (e.g. 1 point) makes the test strict and ESAR will
probably fail it, because updating a structured state costs tokens. A large
margin (e.g. 5 points) makes the test easy and uninteresting. The margin embodies
a judgement about how much overhead is acceptable for the structural benefit, and
that judgement is a research decision rather than an implementation one.

**Default if undecided.** Someone runs a paired t-test against zero, reports
"no significant difference", and calls that non-inferiority.

**Where the answer lives.** `endpoint_decision_gate.md` (as a Week 3 output
alongside the endpoint), and `hypotheses.md` H2′'s note.

---

## Q-08 — Is stopping correctness measured?

**The question.** `stop.reason` records *why* retrieval stopped. Nothing records
whether stopping was *right*.

**Why it matters.** The Stopping Policy (§3.1.E) is one of ESAR's two headline
components, and the strongest empirical motivation for the whole project is that
agents stop too early or too late (AgenticRAGTracer, 22.6% EM). But the record
format cannot express "it stopped too early", so the pilot can report that
stopping *behaved differently* without being able to say whether it behaved
*better*.

**What would change it.** Either:

- A post-hoc label per query (stopped too early / too late / correctly), which is
  manual or LLM-assisted and belongs in failure analysis rather than in the record
  schema; or
- A derived measure — e.g. "the next retrieval call would have added new gold
  evidence" — computable from the retrieval history if one more call were
  available, which it is not.

The first is feasible and is probably the right answer; the second is tempting and
cannot be computed from a run that did not make the call.

**Default if undecided.** The pilot reports stopping frequency and reason, not
stopping quality, and the report must say so — which is weaker than it needs to
be, given that stopping is one of two headline claims.

**Where the answer lives.** `evaluation_protocol.md` §7 already records the
limitation. Adding the label is a Week 5 failure-analysis task, and
`notes/agenticragtracer.md` §5 suggests its diagnostic rubric as a source.
