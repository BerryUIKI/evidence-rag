# Configs

One file per experimental condition. Two jobs, and they are different jobs:

1. **Reproducibility** — spec §14.1 lists eight things every experiment must record. `schema.json` makes them required fields.
2. **Fairness** — spec §7.1 requires six things to be *equivalent* across compared methods. `validate.py` checks that too, and reports violations as errors.

The second is the part that matters. A reproducibility checklist is a promise; an equality check is a test.

## Usage

```bash
python configs/validate.py                              # bundled examples
python configs/validate.py path/to/condition.json       # one or more configs
```

Exit code is 0 only when every config validates, the invalid fixture is rejected, and no comparison family has an undeclared deviation.

## Files

| File | Purpose |
|---|---|
| `schema.json` | The per-condition configuration schema |
| `validate.py` | Validates configs and checks comparison-family fairness |
| `examples/b9_strong_agent.json` | The decisive control |
| `examples/b10_dedup_agent.json` | B9 + a docid blacklist |
| `examples/b11_esar.json` | The proposed method |
| `examples/b3_hybrid_rerank.json` | Single-round reference, in its own family |
| `examples/invalid_config.json` | Negative fixture, 9 expected violations |

## The fairness check

Conditions declare a `comparison_family`. Every member must be identical on: dataset, corpus, model (including version, context window, and sampling params), retriever (including config hash), reranker, every budget cap, source-metadata fields, and evaluation config. A difference is tolerated only if the deviating member declares an `equivalence_overrides` entry naming the field and giving a reason.

`prompt.version` is deliberately **not** in the equality set. B9 and ESAR differ in prompt by construction; that difference *is* the intervention.

`tools.available` is also not in the equality set, because the tool set is exactly where the intervention lives — B10 adds a blacklist, B11 adds a structured state. It is instead compared pairwise, and a capability difference that is not one of the three declared interventions (`scratchpad`, `structured_evidence_state`, `dedup_blacklist`) is reported as unfair.

That distinction caught two real errors while this was being written:

- B9 was given a smaller action space than ESAR. §7.1.1 requires the *same tools* on both sides; withholding `broaden_scope` and friends would have made the comparison measure tool access as well as structure, which is precisely the confound §14.4 forbids. B9 now holds the full action space and lacks only the structured state.
- B3 was initially placed in the same family as the agents. It is single-round; the agents are multi-round. They are not a controlled comparison of anything, and `max_rounds` flagged it immediately. It now sits in `bcp-reference` and is reported as a reference point rather than a hypothesis test.

## Example families

```
bcp-core       B9  strong agent            (full action space, scratchpad, no state)
               B10 B9 + dedup blacklist
               B11 ESAR                     (B9 + structured evidence state)
               
bcp-reference  B3  hybrid + reranker, single round
```

**B6 (Self-RAG) has no config and will not get one in Phase 1.** It requires
fine-tuning a 7B model on 4×A100 and access to reflection-token probabilities,
which its own paper states are unavailable from black-box APIs; this machine has
neither. See `docs/research/literature/notes/self_rag.md` §5 and DECISIONS D-014.
A prompted approximation would not be Self-RAG, and reporting it under that ID
would be the attribution error SPEC §14.4 forbids.

The declared differences inside `bcp-core` are exactly three, and each is one of the interventions:

```
B10 vs B9   : dedup_blacklist
B11 vs B9   : structured_evidence_state
B11 vs B10  : both
```

Anything else that differs is reported as unfair. That is the whole design of the control set expressed as a machine check, rather than as a paragraph in a specification that nobody re-reads before running an experiment.

## Deliberate omissions

**No `config.schema.json` naming collision.** The specification (§13) calls this file `config.schema.json`; it is here named `schema.json` inside a directory that is already called `configs/`, because `configs/config.schema.json` reads badly and the directory is the qualifier. The schema's `$id` points at the canonical repository path.

**No task-specific fields in the core schema.** Gap signals, stopping signals and state versions live under `extensions`, which the equivalence check does not read. This is intentional but has a cost, stated in the schema: *a confound hidden in `extensions` would not be caught*. The rule is that nothing in the core schema may move there.

**No path existence checking.** A config may name an `index_path` that does not exist yet. The check is structural — that the field is present and specific — not environmental, because configs are written before the indexes they reference and failing on that would make the validator useless during setup.
