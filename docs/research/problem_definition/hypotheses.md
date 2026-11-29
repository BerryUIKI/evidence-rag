# Hypotheses

**The hypothesis text below is copied verbatim from SPEC §2.3.** It was reviewed
and rewritten in v1.1 specifically to be falsifiable, and rewriting it again
here would fork the authoritative version. What this file adds is, for each
hypothesis, the operational details the spec does not carry: the proxy variable,
the failure condition, the required contrasts, and what would falsify it in
practice.

Any change to the hypothesis wording must be made in the spec, not here.

---

## H1′ — Evidence-State Awareness

> Under an equivalent retrieval budget, an agent maintaining a structured,
> machine-readable Evidence State achieves higher Budget-Normalized Evidence
> Coverage than an agent with an equivalent-sized natural-language scratchpad
> only (B9).
>
> *Falsified if:* the difference does not exceed the pre-registered minimum
> detectable effect, or B10 (scratchpad plus a docid blacklist) captures most
> of the gain.
>
> *Pre-registration requirement:* the minimum detectable effect must be
> estimated and recorded before the pilot is run.

| | |
|---|---|
| **Primary variable** | Budget-Normalized Evidence Coverage, as selected by the Week 2 decision gate (`endpoint_decision_gate.md`) |
| **Contrast** | B11 vs B9, equated budget |
| **Secondary contrast** | B11 vs B10 — the "most of the gain" clause above has no threshold yet; `evaluation_protocol.md` fixes one |
| **Falsified by** | Effect below MDE; or B10 within the equivalence margin of B11 |
| **Cannot be tested without** | B9 and B10 implemented and sharing B11's tool surface (`configs/README.md`) |
| **Known confound** | If B9's scratchpad is allowed to be arbitrarily large, H1′ becomes a context-window comparison rather than a structure comparison. The scratchpad must be size-matched to the state. |

**The size-matching requirement is not in the spec and is easy to miss.** B9 is
specified as having an "equivalent-sized" scratchpad, but nothing enforces
equivalence. This is `docs/architecture/open_questions.md` Q-06.

---

## H2′ — Gap-Driven Retrieval

> Under strictly equal retrieval-call and token budgets, gap-driven action
> selection (ESAR) achieves Budget-Normalized Evidence Coverage at least as high
> as B9 and higher than B10.
>
> *Falsified if:* ESAR falls below B9 at the stated budget, or does not exceed
> B10 by more than the pre-registered minimum detectable effect.
>
> *Note on the "at least as high as B9" clause:* this is deliberate and is the
> clause that makes the hypothesis non-tautological. Gauging and updating a
> structured state costs tokens and calls. It is entirely possible that this
> overhead cancels the benefit, and the hypothesis must be able to say so.

| | |
|---|---|
| **Primary variable** | Same endpoint as H1′ |
| **Contrasts** | B11 vs B9 (non-inferiority) and B11 vs B10 (superiority) |
| **Falsified by** | B11 below B9; or B11−B10 ≤ MDE |
| **Note** | Two-sided in form, but the two halves are different tests. The B9 half is a non-inferiority test and needs its own margin, not a significance threshold. |

**Non-inferiority needs a margin, and the spec does not set one.** "At least as
high" is not a test until a tolerable degradation is stated. Choosing it after
seeing results converts the test into a description. This is
`docs/architecture/open_questions.md` Q-07 and a Week 3 deliverable in
`endpoint_decision_gate.md`.

---

## H3′ — Budget-Aware Planning

> Under an equal retrieval budget, evidence-state-driven retrieval improves
> evidence coverage **and** end-to-end answer quality relative to B9, with the
> two outcomes measured independently.
>
> *Falsified if:* coverage improves while answer quality does not, or answer
> quality improves without coverage improving (the latter indicates a reasoning
> effect unrelated to retrieval, not support for H3′).
>
> *Independence requirement:* "measured independently" is a reporting obligation,
> not a statement of intent. Coverage and answer correctness must be
> cross-tabulated per query rather than reported as two separate means; a method
> that raises answer accuracy while leaving complete-coverage queries unsolved
> has improved something other than retrieval.

| | |
|---|---|
| **Primary variable** | Two: coverage (from the Week 2 gate) and answer correctness |
| **Reporting form** | The 2×2 of SPEC §9.6, per benchmark, with cell counts |
| **Falsified by** | Movement in only one axis, or movement that is the bottom-left failure signature |
| **Additional check** | Judge agreement rate reported alongside any LLM-judged correctness (SPEC §9.6) |

This is the only hypothesis whose falsification requires the 2×2 rather than a
scalar, which is why §9.6 exists.

---

## H4 — Cross-Environment Generalization

> The same retrieval methodology, with no change to its Evidence State semantics
> or decision rules, holds its advantage over B9 on both a local fixed corpus and
> an external fixed corpus, when each is evaluated separately.
>
> *Deferred falsification condition:* H4 is not falsifiable until H1′–H3′ have
> been established in at least one environment. Its test is therefore scheduled
> for a later phase, and its falsification condition must be written before that
> phase begins — it must specify an effect-size floor below which
> cross-environment transfer is declared to have failed.
>
> H4 is a long-term objective. Phase 1 should focus on H1′–H3′ and must not claim
> cross-environment generalization before it is experimentally established.

| | |
|---|---|
| **Tested in Phase 1?** | **No.** |
| **May Phase 1 results be cited for it?** | **No.** |
| **Why it is stated at all** | So that Phase 2 begins with a condition attached rather than with an aspiration |

---

## Comparison count

Pre-registered, per SPEC §10.2. This is the number the MDE analysis uses, and it
does not change afterwards without a DECISIONS entry.

| | Count |
|---|---|
| Hypotheses tested in Phase 1 | 3 (H1′, H2′, H3′) |
| Benchmarks per hypothesis | 2 (BrowseComp-Plus, MuSiQue), reported separately, never pooled |
| Tier-1 ablations per hypothesis | 2 (No-State, No-Gap), per SPEC §8 |
| **Total planned comparisons** | **12** |

Twelve, not the 18–21 the spec's §10.1 estimate assumed. The reduction comes from
scoping the ablation set to Tier 1 and from not pooling benchmarks. It is
recorded here because MDE depends on it, and because if the ablation set grows
the MDE must be recomputed.

**If the count rises above 12, the MDE analysis is invalidated and must be
rerun.** That is the whole purpose of writing the number down in advance.
