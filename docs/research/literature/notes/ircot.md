# ircot — "Interleaving Retrieval with Chain-of-Thought Reasoning for Knowledge-Intensive Multi-Step Questions"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: ircot`)
**Access:** open (ACL Anthology; full PDF read)
**Read:** full text, 2026-11-30 — including §3 (method), §4 (setup), the metric
footnotes, and Limitations
**Reviewer confidence:** high

---

## 1. What it does

Alternates retrieval with chain-of-thought generation over multiple steps. The
motivating observation is precise and worth quoting, because it is the same
observation this project is built on:

> "this one-step retrieve-and-read approach is insufficient for multi-step QA.
> Here, what to retrieve depends on what has already been retrieved." (§1)

Results: retrieval gains up to 21 points and QA gains up to 15 points with GPT-3
on HotpotQA, 2WikiMultihopQA, MuSiQue and IIRC, plus out-of-distribution gains
and improvements with Flan-T5-large.

## 2. Mechanism — the four questions

### 2.1 Evidence representation: a CoT chain and a bag of paragraphs

Two things accumulate across steps:

1. **The CoT sentences generated so far** — a text reasoning chain.
2. **All paragraphs retrieved so far** — an unordered collection, capped at 15
   (§3.1, footnote 5).

There is **no structured state**. The paragraphs are a set, not a structure: no
links from evidence to subquestions, no notion of which claims are supported, no
gap records. "What has been retrieved" is represented by *being in the list*.

This is the cleanest possible instance of the distinction ESAR claims: a text
construct (the CoT) plus an unstructured collection (the paragraph bag), versus a
queryable structure.

### 2.2 Retrieval decision: a fixed rule, not a policy

> "The CoT-guided retrieval step ('Retrieve') uses **the last generated CoT
> sentence** as a query to retrieve more paragraphs." (§3.1)

That is the entire query-generation mechanism. No selection among actions, no
rewriting strategy, no scope control. The model writes a sentence; the sentence is
the query.

This matters for the baseline ladder: IRCoT's "adaptivity" is **content-driven
but rule-fixed**. The content varies (it is whatever the model said), but the
*mapping* from state to action never does. ESAR's claim is about the mapping, and
IRCoT has none to compare against.

### 2.3 Stopping: a string match or a step cap

> "The process terminates when the generated CoT has 'answer is' or the number of
> steps exceeds a threshold." (§3.1, footnote 4: **set to 8**)

Two conditions, neither of which is about evidence:

- **`"answer is"` in the generated text** — a *fluency* signal. The model stops
  because it has written the phrase, not because the evidence supports a
  conclusion. A model that hallucinates an early answer stops early; one that
  never produces the string runs to the cap.
- **8 steps** — a hard ceiling.

**This is the precise weakness ESAR's Stopping Policy targets**, and it is a
better argument than the abstract's. IRCoT cannot distinguish "the evidence is
sufficient" from "the language model sounded finished."

### 2.4 Budget: fixed caps, not adaptive

| Constraint | Value |
|---|---|
| Paragraphs per step (K) | {2, 4, 6, 8}, tuned on dev |
| Maximum steps | 8 |
| Maximum total paragraphs | 15 |

Every cap is fixed before the run and identical for every query. Nothing in
IRCoT allocates budget differently based on how much evidence a question needs.
The authors say the cost is a limitation (see §3).

## 3. The authors name this project's problem as future work

From Limitations:

> "The performance gain of IRCoT retriever and QA … come with an additional
> computational cost. This is because IRCoT makes a separate call to an (L)LM for
> each sentence of CoT. **Future work can focus on, for instance, dynamically
> deciding when to retrieve more information and when to perform additional
> reasoning with the current information.**"

This is the baseline's own authors saying that *dynamic decision-making about
when to retrieve more* is open. It is the strongest available citation that the
problem this project targets is recognised as unsolved by the people who built
the closest iterative baseline.

**What it does not support:** that ESAR is the answer. It supports the problem,
not the solution. The distinction matters and must survive into any draft.

## 4. Intersection with ESAR

Substantial, on three axes, and all three are places where ESAR claims to differ:

| Axis | IRCoT | ESAR |
|---|---|---|
| Multi-round retrieval driven by current state | Yes | Yes |
| Retrieval query derived from reasoning | Yes — last CoT sentence | Yes — but selected from an action space |
| Evidence accumulates across steps | Yes — a bag of ≤15 paragraphs | Yes — structured items |
| **State representation** | Text chain + bag | Machine-readable structure |
| **Action selection** | Fixed rule | Policy over five actions |
| **Stopping signal** | String match or step cap | Evidence sufficiency and budget |

The first three are shared. The last three are the entire difference, and they map
exactly onto B9's purpose: B9 has a scratchpad (like IRCoT's text chain) and no
structure, so **B9 is a stronger, better-controlled version of what IRCoT does**.
If ESAR cannot beat B9, it certainly cannot beat a well-tuned IRCoT, and the
comparison with IRCoT is uninformative either way.

That is the precise reason B5 is the mid-tier control and not the decisive one.

## 5. A methodological precedent this project should adopt

This is the most practically useful thing in the paper, and it is in a footnote.

IRCoT explicitly **rejects Recall@k and Precision@k** as metrics here:

> "our retrieved documents are not ranked, making standard information retrieval
> metrics such as MAP and DCG inapplicable. Further, we can only limit the number
> of retrieved paragraphs per step to K. Since **the total number of reasoning
> steps varies for questions**, and in some cases, we don't even obtain all K
> paragraphs in a given step, the total number of retrieved paragraphs also
> varies (even though capped at 15). This makes Recall@k, Precision@k, etc., also
> not applicable as metrics for any given k." (footnote 7)

Their solution:

> "**We allow a maximum of 15 paragraphs for all retriever systems and measure the
> recall of the gold paragraphs among the retrieved set** of paragraphs."

**This is exactly the budget-normalized coverage endpoint that SPEC §9.5
proposes**, published in 2023, with the reasoning spelled out: when the retrieved
set size varies by condition, you fix a maximum pool for every system and measure
gold recall within whatever was actually retrieved.

Three consequences for this project:

1. **The endpoint has precedent.** `gold_relative_coverage` over `final_docids`
   under an equated cap is not an invention of this project; it is the metric
   IRCoT used and justified. Cite it.
2. **The justification transfers.** `evaluation_protocol.md` §2.1 currently argues
   for the metric on headroom grounds. That argument is right but incomplete — it
   should also say *why* a per-k metric is invalid when conditions retrieve
   different numbers of documents, citing IRCoT.
3. **The 2×2 has a companion.** IRCoT pairs retrieval recall with QA score
   separately, for the same reason this project does: the two move independently.

## 6. What is not answered

- Whether IRCoT's stopping-by-string-match causes early stopping in practice.
  The paper does not analyse its own termination behaviour; it reports that CoTs
  contain fewer factual errors, not why they stop.
- How sensitive results are to the 8-step cap — no ablation of the cap is given.
- Whether the "last CoT sentence as query" rule admits a better alternative. The
  paper does not compare against any other query-generation mechanism.

The last one is notable: **the fixed rule is never compared to an adaptive one.**
That is the gap ESAR targets, and it is genuinely untested in IRCoT.

## 7. Unverified

Nothing load-bearing. Read from the text throughout.

One thing not checked: the reported gain figures have not been reproduced here.
They are from the paper's own harness, using `code-davinci-002`, which the
authors note was subsequently deprecated — a reproducibility caveat worth carrying
if anyone tries to match their numbers.

## 8. Effect on this project

**`contribution_boundary.md`** — add a short section on IRCoT stating the
three-axis overlap and why B5 is not the decisive comparison. The useful framing:
IRCoT proves multi-round CoT-guided retrieval works; it does not test whether the
*decision rule* matters, because it has only one.

**`evaluation_protocol.md` §2.1** — add the methodological citation. The metric is
sound and now has a precedent from the closest iterative baseline, which is a
stronger argument than the headroom argument alone.

**`research_gap_matrix.md`** — IRCoT's row can be filled.

**`notes/tacer.md`** — no change needed, but note that IRCoT's authors and TACER's
authors independently point at the same open problem from opposite ends
(decision-making during retrieval vs. context allocation after it). Two
independent acknowledgements strengthen the motivation section without
strengthening any claim about ESAR.
