# self_rag — "Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: self_rag`)
**Access:** open (ICLR 2024 proceedings; full PDF read)
**Read:** full text, 2026-11-30 — method, training, inference, and appendices
**Reviewer confidence:** high

---

## 1. What it does

Trains an LM to generate **reflection tokens** alongside its output, and uses those
tokens to control retrieval and to critique its own generation. The reflection
tokens are inserted into the training corpus offline by a critic model, so the
generator learns to emit them as ordinary next-token predictions.

Four token types (Table 1):

| Token | Input | Output |
|---|---|---|
| `Retrieve` | x, d | {yes, no, continue} — decides when to retrieve |
| `IsRel` | x, d, y | {relevant, irrelevant} — d is useful for x |
| `IsSup` | x, d, y | {fully supported, partially supported, no support} — every verification-worthy statement in y is supported by d |
| `IsUse` | x, d, y | {5,4,3,2,1} — y is a useful response to x |

It outperforms ChatGPT and retrieval-augmented Llama2-chat on open-domain QA and
several other tasks.

## 2. Mechanism — the four questions, and the fifth that matters for this project

### 2.1 Evidence representation: nothing persists

**This is the central finding for this project.** Self-RAG has **no state
whatsoever** across retrieval rounds.

- At each segment step, when retrieval triggers, the retriever returns **K
  passages** (§3.3).
- The generator processes **each passage in parallel** and produces K candidate
  continuations.
- A segment-level beam search keeps the top-B continuations.

There is no accumulation of evidence across steps, no record of what has been
retrieved, no set of established facts. The reflection tokens are *per-segment
and per-passage judgements*, not a representation of task state. `IsSup` scores
the current segment against the current passage; it does not know what earlier
segments established.

**So Self-RAG is not an iterative-retrieval method at all in the sense ESAR cares
about.** It is a *conditional-retrieval single-pass* method: it decides *whether*
to retrieve, not *what else* to retrieve given what it already has.

### 2.2 Retrieval decision: a learned token, thresholded

Two modes:

1. **Adaptive** — the model predicts the `Retrieve` token; `yes` triggers retrieval.
2. **Thresholded** — if the normalised probability of `Retrieve=yes` exceeds a
   configured threshold, retrieval triggers. "Larger λ results in less retrieval"
   (§5).

The decision is **whether**, and it is made from the model's own token
probability. It is not a decision about what to search for.

### 2.3 Stopping: not a stopping problem

Self-RAG does not decide when to stop *retrieving* in the multi-round sense,
because it does not run multiple retrieval rounds. Retrieval is triggered or not
at each segment, and generation ends when the sequence ends.

The `IsSup` and `IsUse` critiques can enforce "hard control" — regenerating when
a segment scores badly — but that is a **regeneration loop, not a retrieval loop**.

**Comparing this to ESAR's Stopping Policy is therefore a category error**, and it
must not appear in the comparison matrix as if it were the same question.

### 2.4 Budget: a decoding-time weighting, not a cap

| Control | Mechanism |
|---|---|
| Retrieval frequency | Threshold λ on `Retrieve=yes` probability |
| Segment choice | Beam search score = `p(y\|x,d) + Σ w_G·s_G` over IsRel, IsSup, IsUse |
| Critique weights | Soft constraints via weights, or hard constraints on selected tokens |

There is no retrieval-call budget and no token cap in ESAR's sense. The "budget"
is a set of decoding weights, tuned per task.

### 2.5 The finding that decides B6: **it cannot run on a closed API**

From Appendix A.2:

> "to make the most use of the Self-RAG potential, we need to use the **token
> probabilities for the reflection tokens**, which may not be always available for
> black box proprietary LM APIs. Note that at the time of submission, ChatGPT and
> GPT-4 do not support long probability information, **preventing us from applying
> the Self-RAG algorithm to such models.**"

And the training cost (Appendix B.1):

> "We use **4 Nvidia A100 with 80GB memory** to train our models. All models are
> trained for 3 epochs with a batch size of 128…"

with separate 7B and 13B variants, and inference on 1–2× 24GB GPUs.

## 3. Intersection with ESAR

Narrower than it looks from the abstract, and narrower than SPEC §7's baseline
plan assumed.

| | Self-RAG | ESAR |
|---|---|---|
| Multi-round retrieval | **No** — conditional retrieval within one generation | Yes |
| Evidence accumulates | **No** | Yes |
| Retrieval decision basis | Learned token probability | Gap analysis over structured state |
| Stopping | Not applicable | Core claim |
| Decides *what* to retrieve | No | Yes |

The one genuine overlap: **both move the retrieval decision inside the model's
generation loop rather than leaving it to a fixed pipeline.** Self-RAG does it by
learning a token; ESAR by reading a state. Both are answers to "when should we
retrieve more?" at different levels of instrumentation.

## 4. Difference from ESAR

- **Self-RAG answers "whether"; ESAR answers "what".** These are different
  questions, and the comparison is therefore not like-for-like.
- Self-RAG has no stopping policy in ESAR's sense, so the Stopping Policy
  comparison is not meaningful.
- Self-RAG's critique is per-segment and local; ESAR's gap detection is
  task-global.

## 5. The baseline feasibility problem — this is the actionable finding

SPEC §7 already warned that Self-RAG "may require a specially trained model" and
that its differences must be documented. The full text makes this concrete and
worse than the spec assumed:

| Requirement | This machine |
|---|---|
| Fine-tuning a 7B model, 3 epochs, batch 128 | Not feasible — no GPU in the working stack (D-011 established torch is CPU-only) |
| Token probabilities for reflection tokens | Not available from the Claude API |
| 4× A100 80GB at training time | Unavailable |

**B6 as specified cannot be run.** The options:

| Option | Consequence |
|---|---|
| Use the authors' released checkpoint (Llama2-7B-Self-RAG) | Requires local inference; CPU at ~40 docs/s embedding throughput implies generation is far slower; and it introduces a *different base model*, which SPEC §7.1 forbids for a controlled comparison |
| Reimplement the reflection tokens as prompted judgements over Claude, no training | That is **not Self-RAG** — it is a prompt-engineered approximation resting on a different mechanism. It would need to be labelled as such, not as B6 |
| Drop B6 | The baseline ladder loses a reference point but no hypothesis depends on it |
| Defer B6 to Phase 2 with dedicated compute | Honest; the ladder is unchanged for Phase 1 |

**Recommendation (to be recorded in `DECISIONS.md`):** drop B6 from Phase 1 and
record why. B6 is not on the critical path — the decisive comparison is B9/B10, and
B5 already covers iterative retrieval. Carrying a baseline that cannot be run
fairly is worse than not carrying it, because a table with a mislabelled B6 invites
exactly the attribution error SPEC §14.4 forbids.

If a prompted-critique approximation is ever wanted, it must be reported under a
new ID with the deviation stated, never under B6.

## 6. What is not answered

- How much of Self-RAG's gain comes from the fine-tuning rather than from the
  reflection tokens. No ablation trains the same model without the tokens.
- Whether the adaptive threshold transfers across retriever quality. The paper
  studies λ on two datasets only.

The first matters for this project: if most of the gain is fine-tuning, then
comparing ESAR to a Self-RAG checkpoint would be comparing against a **different
model**, which is the confound B9 exists to remove.

## 7. Unverified

Nothing load-bearing. Read from the text throughout, including both the
limitation on proprietary APIs and the training compute.

## 8. Effect on this project

**`configs/examples/`** — no Self-RAG config will be written. The previous plan
implied one with an `equivalence_overrides` entry; that is now moot, and the reason
is stronger than "it is inconvenient."

**`configs/README.md`** — the example family list assumes a B6 config will arrive.
It will not. Needs a sentence.

**`hypotheses.md`** — no change; no hypothesis depends on B6.

**`research_gap_matrix.md`** — Self-RAG's row can be filled, and the
`Adaptive stopping` cell is not `no` — it is **not applicable**, which is a
different value from anything the legend currently offers.
