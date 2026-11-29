# Paper review template

Standard shape for every file in `notes/`. The template exists to prevent one
specific failure: a review that reads like a summary but is actually the
reviewer's expectation of what the paper should say.

## Rules

1. **Every mechanism claim carries a source.** A section reference, a page
   number, or a quoted sentence. If it cannot be sourced, it does not go in.
2. **Separate what is known from what is inferred.** There is a section for
   each, and inference never migrates into the known section because it felt
   confident.
3. **Intersection before difference.** The section comparing the paper to ESAR
   starts with what they share. A review that opens with the differences is
   usually rationalising a boundary rather than finding one.
4. **Unknown is a legitimate value.** "The paper does not say" is a finding. It
   is not a gap to be filled from plausibility.

---

## Template

```markdown
# <paper id> — <short title>

**Registry entry:** docs/research/literature/paper_registry.yaml
**Access:** <open | open_abstract | closed>
**Read:** <date>, <how much of it: abstract only / sections 1-4 / full>
**Reviewer confidence:** <high | medium | low — and why>

## 1. What it does

One paragraph, sourced. Problem, method, result. No evaluation.

## 2. Mechanism

The part future work depends on. Be concrete enough that a reader could
reimplement the mechanism from this section alone; if that is not possible
because the paper does not give the detail, say so here.

- **Evidence representation:** what is maintained, in what form, updated when.
  If the answer is "nothing structured", that is the answer.
- **Retrieval decisions:** what triggers a retrieval, what chooses the query.
- **Stopping:** how termination is decided, and on what signal.
- **Budget:** whether retrieval cost is tracked or bounded.

Each bullet sources the section it comes from.

## 3. Intersection with ESAR

Where the two overlap, stated plainly and first. This is the section that
determines whether the contribution boundary has to move.

## 4. Difference from ESAR

Only after §3. Each claimed difference names the dimension it lives on —
timing, action space, signal, state representation, or budget — and cites the
ESAR spec section it differs from.

A difference that cannot be named on one of those dimensions is probably not
a difference.

## 5. What is reusable

Components worth borrowing, and the cost of borrowing them. Code, prompts,
metric definitions, dataset handling.

## 6. What is not answered

Questions the paper leaves open that bear on this project. Phrased as
questions, not as gaps the paper should have filled.

## 7. Unverified

Everything the reviewer believes but could not source from the text. Explicitly
marked so that later readers know which parts of this note are load-bearing and
which are inference.

## 8. Effect on this project

What changes, if anything: the contribution boundary, the baseline plan, the
evaluation protocol, the evidence-state schema. Cross-reference the specific
file that would change.
```

---

## Special case: closed access

For papers with `access_status: closed` (currently only SC-RAG, per DECISIONS
D-001), the template collapses to:

```markdown
# <paper id> — <short title>

**Registry entry:** ...
**Access:** closed
**What is known:** bibliographic record only — title, authors, venue, year, DOI.
**Mechanism:** unknown. Not inferred from the title.
**Effect on this project:** no priority claim is made over this work; see
DECISIONS D-001.
```

The title is allowed to inform one thing: that the named mechanism is
self-corrective chain-of-thought, which is a reasoning-trace construct rather
than a state construct. Anything beyond that is invention.
